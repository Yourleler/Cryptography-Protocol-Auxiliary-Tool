import json
import logging
import threading
import requests
from django.conf import settings
from django.db import close_old_connections
from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.proofs.models import ProofGeneration, ProofValidation
from apps.proofs.serializers import (
    ProofGenerationSerializer, ProofValidationSerializer,
)

logger = logging.getLogger(__name__)

# 异步任务临时缓存（存储RAG引用等附加数据）
_task_extra = {}

# 默认生成参数
_DEFAULT_CONFIG = {'rag_top_k': 3, 'temperature': 0.3, 'top_p': 0.8}


def _get_gen_config():
    """返回生成参数（使用默认值）"""
    return dict(_DEFAULT_CONFIG)


def call_llm_api(prompt, model=None, max_retries=3, temperature=None, top_p=None):
    """调用LLM API（DeepSeek，OpenAI兼容格式）"""
    import time as _time
    api_key = settings.DEEPSEEK_API_KEY
    base_url = settings.DEEPSEEK_BASE_URL
    if not api_key:
        return None, 'DeepSeek API Key未配置，请在.env中设置DEEPSEEK_API_KEY'
    if model is None:
        model = 'deepseek-chat'
    cfg = _get_gen_config()
    chat_url = f'{base_url}/v1/chat/completions'
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
    }
    system_msg = (
        '你是一个密码学证明辅助工具。请严格使用纯文本格式输出，'
        '禁止使用任何Markdown语法（如**加粗**、***、### 标题、- 列表等），'
        '禁止使用LaTeX数学公式（如\\(、\\)、\\[、\\]、$等）。'
        '数学符号请直接使用普通文本或Unicode字符表示，例如用 g^x 表示幂次，用 Z_q 表示整数群。'
        '输出应为可直接阅读的纯文本段落，用数字编号和缩进来组织结构。'
    )
    payload = {
        'model': model,
        'messages': [
            {'role': 'system', 'content': system_msg},
            {'role': 'user', 'content': prompt},
        ],
        'temperature': temperature if temperature is not None else cfg['temperature'],
        'top_p': top_p if top_p is not None else cfg['top_p'],
    }
    last_error = ''
    for attempt in range(max_retries):
        try:
            resp = requests.post(chat_url, json=payload, headers=headers, timeout=180)
            result = resp.json()
            if 'choices' in result and result['choices']:
                return result['choices'][0]['message']['content'], None
            err_msg = result.get('error', {}).get('message', '调用失败')
            last_error = err_msg
            if 'rate limit' in err_msg.lower() or resp.status_code == 429:
                wait = 10 + attempt * 15
                logger.warning(f'[DeepSeek] 限流, {wait}s后重试 (attempt {attempt+1}/{max_retries})')
                _time.sleep(wait)
                continue
            return None, err_msg
        except requests.exceptions.Timeout:
            last_error = '请求超时'
            wait = 10 + attempt * 10
            logger.warning(f'[DeepSeek] 超时, {wait}s后重试 (attempt {attempt+1}/{max_retries})')
            _time.sleep(wait)
            continue
        except Exception as e:
            return None, str(e)
    return None, f'重试{max_retries}次仍失败: {last_error}'


def _run_generate_task(generation_id, prompt, input_text, use_rag):
    """后台线程：执行RAG检索 + LLM生成"""
    try:
        close_old_connections()
        rag_cases = []
        rag_context = ''

        cfg = _get_gen_config()
        if use_rag:
            try:
                from apps.proofs.rag_service import build_rag_context
                rag_context, rag_cases = build_rag_context(input_text, top_k=int(cfg['rag_top_k']))
            except Exception as e:
                logger.warning(f'RAG检索失败: {e}')

        final_prompt = prompt
        if rag_context:
            final_prompt = f'以下是与用户问题相关的密码学证明参考案例：\n\n{rag_context}\n\n---\n请基于以上参考案例的证明思路和方法，对用户的问题给出完整的证明：\n\n{prompt}'

        result, error = call_llm_api(final_prompt)

        gen = ProofGeneration.objects.get(pk=generation_id)
        if error:
            gen.status = 'failed'
            gen.output_text = f'生成失败: {error}'
        else:
            gen.output_text = result
            gen.status = 'completed'
        gen.save()

        _task_extra[f'gen_{generation_id}'] = {
            'rag_refs': [{'id': c.get('id'), 'title': c.get('title'), 'score': round(c.get('score', 0), 3), 'source': c.get('source', 'case')} for c in rag_cases]
        }
    except Exception as e:
        logger.error(f'生成任务异常: {e}')
        try:
            gen = ProofGeneration.objects.get(pk=generation_id)
            gen.status = 'failed'
            gen.output_text = f'生成异常: {str(e)}'
            gen.save()
        except Exception:
            pass
    finally:
        close_old_connections()


def _run_validate_task(validation_id, input_proof):
    """后台线程：执行RAG漏洞检索 + LLM校验"""
    try:
        close_old_connections()
        vuln_context = ''
        try:
            from apps.proofs.rag_service import build_vulnerability_context
            vuln_context = build_vulnerability_context(input_proof, top_k=3)
        except Exception as e:
            logger.warning(f'RAG漏洞检索失败: {e}')

        vuln_ref = f'\n\n{vuln_context}\n' if vuln_context else ''

        prompt = f"""请作为密码学证明逻辑校验专家，分析以下证明步骤，识别可能存在的逻辑漏洞并给出改进建议：
{vuln_ref}
证明步骤：
{input_proof}

请按以下格式输出：
1. 逻辑完整性分析
2. 发现的问题（如有）
3. 改进建议"""

        result, error = call_llm_api(prompt)

        val = ProofValidation.objects.get(pk=validation_id)
        if error:
            val.result = 'failed'
            val.issues_found = f'校验失败: {error}'
        else:
            val.issues_found = result or ''
            val.result = 'has_issues' if result and '问题' in result else 'pass'
        val.save()
    except Exception as e:
        logger.error(f'校验任务异常: {e}')
        try:
            val = ProofValidation.objects.get(pk=validation_id)
            val.result = 'failed'
            val.issues_found = f'校验异常: {str(e)}'
            val.save()
        except Exception:
            pass
    finally:
        close_old_connections()


class ProofGenerateView(APIView):
    def post(self, request):
        input_text = request.data.get('input_text', '')
        template_id = request.data.get('template_id')
        use_rag = request.data.get('use_rag', True)
        if not input_text:
            return Response({'code': 400, 'message': '请输入证明描述'}, status=status.HTTP_400_BAD_REQUEST)

        prompt = input_text
        template = None

        if template_id:
            from apps.prompts.models import PromptTemplate
            try:
                template = PromptTemplate.objects.get(pk=template_id, status='approved')
                prompt = template.content.replace('{input}', input_text)
                template.usage_count += 1
                template.save(update_fields=['usage_count'])
            except PromptTemplate.DoesNotExist:
                pass

        generation = ProofGeneration.objects.create(
            user=request.user,
            input_text=input_text,
            prompt_template=template,
            status='processing'
        )

        # 启动后台线程异步执行
        thread = threading.Thread(
            target=_run_generate_task,
            args=(generation.id, prompt, input_text, use_rag),
            daemon=True
        )
        thread.start()

        return Response({
            'code': 200,
            'message': '任务已提交',
            'data': {'id': generation.id, 'status': 'processing'}
        })


class ProofValidateView(APIView):
    def post(self, request):
        input_proof = request.data.get('input_proof', '')
        generation_id = request.data.get('generation_id')
        if not input_proof:
            return Response({'code': 400, 'message': '请输入证明步骤'}, status=status.HTTP_400_BAD_REQUEST)

        validation = ProofValidation.objects.create(
            proof_generation_id=generation_id,
            user=request.user,
            input_proof=input_proof,
            issues_found='',
            suggestions='',
            result='pass'
        )

        # 启动后台线程异步执行
        thread = threading.Thread(
            target=_run_validate_task,
            args=(validation.id, input_proof),
            daemon=True
        )
        thread.start()

        return Response({
            'code': 200,
            'message': '校验任务已提交',
            'data': {'id': validation.id, 'status': 'processing'}
        })


class ProofTaskStatusView(APIView):
    """轮询任务状态"""
    def get(self, request, task_type, task_id):
        if task_type == 'generate':
            try:
                gen = ProofGeneration.objects.get(pk=task_id, user=request.user)
            except ProofGeneration.DoesNotExist:
                return Response({'code': 404, 'message': '任务不存在'}, status=status.HTTP_404_NOT_FOUND)
            data = ProofGenerationSerializer(gen).data
            extra = _task_extra.pop(f'gen_{task_id}', {})
            data['rag_refs'] = extra.get('rag_refs', [])
            return Response({'code': 200, 'data': data})

        elif task_type == 'validate':
            try:
                val = ProofValidation.objects.get(pk=task_id, user=request.user)
            except ProofValidation.DoesNotExist:
                return Response({'code': 404, 'message': '任务不存在'}, status=status.HTTP_404_NOT_FOUND)
            data = ProofValidationSerializer(val).data
            return Response({'code': 200, 'data': data})

        return Response({'code': 400, 'message': '无效的任务类型'}, status=status.HTTP_400_BAD_REQUEST)


class ProofHistoryView(APIView):
    def get(self, request):
        generations = ProofGeneration.objects.filter(user=request.user)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 10))
        total = generations.count()
        generations = generations[(page - 1) * page_size:page * page_size]
        serializer = ProofGenerationSerializer(generations, many=True)
        return Response({'code': 200, 'data': {'list': serializer.data, 'total': total}})


class ValidationHistoryView(APIView):
    def get(self, request):
        validations = ProofValidation.objects.filter(user=request.user)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 10))
        total = validations.count()
        validations = validations[(page - 1) * page_size:page * page_size]
        serializer = ProofValidationSerializer(validations, many=True)
        return Response({'code': 200, 'data': {'list': serializer.data, 'total': total}})


class ModelAnalyticsView(APIView):
    def get(self, request):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        total_generations = ProofGeneration.objects.count()
        completed_generations = ProofGeneration.objects.filter(status='completed').count()
        total_validations = ProofValidation.objects.count()
        pass_validations = ProofValidation.objects.filter(result='pass').count()
        issue_validations = ProofValidation.objects.filter(result='has_issues').count()
        from apps.prompts.models import PromptTemplate
        total_templates = PromptTemplate.objects.filter(status='approved').count()
        return Response({
            'code': 200,
            'data': {
                'total_generations': total_generations,
                'completed_generations': completed_generations,
                'generation_success_rate': round(completed_generations / max(total_generations, 1) * 100, 1),
                'total_validations': total_validations,
                'pass_validations': pass_validations,
                'issue_validations': issue_validations,
                'vulnerability_detection_rate': round(issue_validations / max(total_validations, 1) * 100, 1),
                'total_templates': total_templates,
            }
        })


