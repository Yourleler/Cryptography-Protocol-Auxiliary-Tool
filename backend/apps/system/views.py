from django.db.models import Count
from django.db.models.functions import TruncDate
from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from apps.system.models import AuditLog
from apps.system.serializers import AuditLogSerializer
from apps.users.models import User
from apps.cases.models import ProofCase
from apps.prompts.models import PromptTemplate
from apps.proofs.models import ProofGeneration, ProofValidation


class DashboardStatsView(APIView):
    def get(self, request):
        if request.user.role not in ('admin', 'developer'):
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)

        is_admin = request.user.role == 'admin'

        if is_admin:
            # 管理员：全局统计
            rag_case_count = 0
            rag_template_count = 0
            try:
                from apps.proofs.rag_service import case_index, template_index
                case_index.load()
                template_index.load()
                rag_case_count = case_index.index.ntotal if case_index.index else 0
                rag_template_count = template_index.index.ntotal if template_index.index else 0
            except Exception:
                pass
            data = {
                'role': 'admin',
                'user_count': User.objects.filter(role='user').count(),
                'developer_count': User.objects.filter(role='developer').count(),
                'case_count': ProofCase.objects.filter(status='approved').count(),
                'pending_case_count': ProofCase.objects.filter(status='pending').count(),
                'template_count': PromptTemplate.objects.filter(status='approved').count(),
                'pending_template_count': PromptTemplate.objects.filter(status='pending').count(),
                'generation_count': ProofGeneration.objects.count(),
                'validation_count': ProofValidation.objects.count(),
                'rag_case_count': rag_case_count,
                'rag_template_count': rag_template_count,
            }
            recent_qs = ProofGeneration.objects
        else:
            # 开发者：个人统计
            my_cases = ProofCase.objects.filter(author=request.user)
            my_templates = PromptTemplate.objects.filter(author=request.user)
            my_generations = ProofGeneration.objects.filter(user=request.user)
            data = {
                'role': 'developer',
                'my_case_total': my_cases.count(),
                'my_case_approved': my_cases.filter(status='approved').count(),
                'my_case_pending': my_cases.filter(status='pending').count(),
                'my_case_draft': my_cases.filter(status='draft').count(),
                'my_template_total': my_templates.count(),
                'my_template_approved': my_templates.filter(status='approved').count(),
                'my_template_pending': my_templates.filter(status='pending').count(),
                'my_template_draft': my_templates.filter(status='draft').count(),
                'my_generation_count': my_generations.count(),
                'my_validation_count': ProofValidation.objects.filter(user=request.user).count(),
            }
            recent_qs = my_generations

        recent_generations = (
            recent_qs
            .annotate(date=TruncDate('created_at'))
            .values('date')
            .annotate(count=Count('id'))
            .order_by('-date')[:7]
        )
        data['recent_generations'] = list(recent_generations)
        return Response({'code': 200, 'data': data})


class AuditLogView(APIView):
    def get(self, request):
        if request.user.role != 'admin':
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        logs = AuditLog.objects.all()
        action = request.query_params.get('action', '')
        if action:
            logs = logs.filter(action__icontains=action)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        total = logs.count()
        logs = logs[(page - 1) * page_size:page * page_size]
        serializer = AuditLogSerializer(logs, many=True)
        return Response({'code': 200, 'data': {'list': serializer.data, 'total': total}})


class FileUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({'code': 400, 'message': '请选择文件'}, status=status.HTTP_400_BAD_REQUEST)
        from django.core.files.storage import default_storage
        from django.conf import settings
        path = default_storage.save(file.name, file)
        url = request.build_absolute_uri(f'{settings.MEDIA_URL}{path}')
        return Response({'code': 200, 'message': '上传成功', 'data': {'url': url, 'path': path}})


class SemanticSearchView(APIView):
    """语义搜索接口（案例/模板）"""
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        query = request.query_params.get('q', '')
        search_type = request.query_params.get('type', 'cases')
        top_k = int(request.query_params.get('top_k', 5))
        if not query:
            return Response({'code': 400, 'message': '请输入搜索关键词'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            if search_type == 'templates':
                from apps.proofs.rag_service import search_similar_templates
                results = search_similar_templates(query, top_k)
            else:
                from apps.proofs.rag_service import search_similar_cases
                results = search_similar_cases(query, top_k)
            return Response({'code': 200, 'data': results})
        except Exception as e:
            return Response({'code': 500, 'message': f'搜索失败: {str(e)}'})
