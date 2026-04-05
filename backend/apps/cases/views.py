from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from apps.cases.models import ProofCase, Favorite
from apps.cases.serializers import (
    ProofCaseSerializer, ProofCaseListSerializer,
    FavoriteSerializer,
)
from apps.system.utils import log_action


class PublicCaseListView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        proof_type = request.query_params.get('proof_type', '')
        keyword = request.query_params.get('keyword', '')
        cases = ProofCase.objects.filter(status='approved')
        if proof_type:
            cases = cases.filter(proof_type=proof_type)
        if keyword:
            cases = cases.filter(title__icontains=keyword)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 10))
        total = cases.count()
        cases = cases[(page - 1) * page_size:page * page_size]
        serializer = ProofCaseListSerializer(cases, many=True)
        return Response({'code': 200, 'data': {'list': serializer.data, 'total': total}})


class PublicCaseDetailView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, pk):
        try:
            case = ProofCase.objects.get(pk=pk, status='approved')
        except ProofCase.DoesNotExist:
            return Response({'code': 404, 'message': '案例不存在'}, status=status.HTTP_404_NOT_FOUND)
        case.view_count += 1
        case.save(update_fields=['view_count'])
        serializer = ProofCaseSerializer(case, context={'request': request})
        return Response({'code': 200, 'data': serializer.data})


class CaseManageView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        if request.user.role == 'admin':
            cases = ProofCase.objects.all()
        else:
            cases = ProofCase.objects.filter(author=request.user)
        status_filter = request.query_params.get('status', '')
        if status_filter:
            cases = cases.filter(status=status_filter)
        keyword = request.query_params.get('keyword', '')
        if keyword:
            cases = cases.filter(title__icontains=keyword)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 10))
        total = cases.count()
        cases = cases[(page - 1) * page_size:page * page_size]
        serializer = ProofCaseListSerializer(cases, many=True)
        return Response({'code': 200, 'data': {'list': serializer.data, 'total': total}})

    def post(self, request):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        if request.user.role != 'admin' and data.get('status') not in (None, '', 'draft', 'pending'):
            data['status'] = 'draft'
        serializer = ProofCaseSerializer(data=data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        obj = serializer.save(author=request.user)
        log_action(request.user, '创建案例', 'case', obj.id, f'创建案例「{obj.title}」', request)
        return Response({'code': 200, 'message': '创建成功', 'data': serializer.data})


class CaseDetailManageView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request, pk):
        try:
            case = ProofCase.objects.get(pk=pk)
        except ProofCase.DoesNotExist:
            return Response({'code': 404, 'message': '案例不存在'}, status=status.HTTP_404_NOT_FOUND)
        if request.user.role == 'admin' or case.author == request.user:
            serializer = ProofCaseSerializer(case, context={'request': request})
            return Response({'code': 200, 'data': serializer.data})
        return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)

    def put(self, request, pk):
        try:
            case = ProofCase.objects.get(pk=pk)
        except ProofCase.DoesNotExist:
            return Response({'code': 404, 'message': '案例不存在'}, status=status.HTTP_404_NOT_FOUND)
        if request.user.role != 'admin' and case.author != request.user:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        if request.user.role != 'admin' and data.get('status') not in (None, '', 'draft', 'pending'):
            data['status'] = case.status
        serializer = ProofCaseSerializer(case, data=data, partial=True, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        log_action(request.user, '更新案例', 'case', pk, f'更新案例「{case.title}」', request)
        return Response({'code': 200, 'message': '更新成功', 'data': serializer.data})

    def delete(self, request, pk):
        try:
            case = ProofCase.objects.get(pk=pk)
        except ProofCase.DoesNotExist:
            return Response({'code': 404, 'message': '案例不存在'}, status=status.HTTP_404_NOT_FOUND)
        if request.user.role != 'admin' and case.author != request.user:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        title = case.title
        case.delete()
        log_action(request.user, '删除案例', 'case', pk, f'删除案例「{title}」', request)
        return Response({'code': 200, 'message': '删除成功'})


class CaseAuditView(APIView):
    def put(self, request, pk):
        if request.user.role != 'admin':
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        try:
            case = ProofCase.objects.get(pk=pk)
        except ProofCase.DoesNotExist:
            return Response({'code': 404, 'message': '案例不存在'}, status=status.HTTP_404_NOT_FOUND)
        action = request.data.get('action')
        if action == 'approve':
            case.status = 'approved'
        elif action == 'reject':
            case.status = 'rejected'
        else:
            return Response({'code': 400, 'message': '无效操作'}, status=status.HTTP_400_BAD_REQUEST)
        case.save()
        # 审核通过后自动更新RAG向量索引
        if action == 'approve':
            try:
                from apps.proofs.rag_service import case_index
                text = f'{case.title} {case.proof_type} {case.description} {case.content[:500]}'
                meta = {
                    'id': case.id,
                    'title': case.title,
                    'proof_type': case.proof_type,
                    'description': case.description[:200],
                    'content_preview': case.content[:300],
                }
                case_index.add_item(text, meta)
            except Exception:
                pass
        label = '通过' if action == 'approve' else '拒绝'
        log_action(request.user, f'审核案例({label})', 'case', pk, f'{label}案例「{case.title}」', request)
        return Response({'code': 200, 'message': '审核完成'})


class FavoriteView(APIView):
    def get(self, request):
        target_type = request.query_params.get('target_type', '')
        favs = Favorite.objects.filter(user=request.user)
        if target_type:
            favs = favs.filter(target_type=target_type)
        serializer = FavoriteSerializer(favs, many=True)
        data = serializer.data
        for item in data:
            if item['target_type'] == 'case':
                try:
                    case = ProofCase.objects.get(pk=item['target_id'])
                    item['title'] = case.title
                    item['description'] = case.description
                except ProofCase.DoesNotExist:
                    item['title'] = '已删除'
                    item['description'] = ''
            elif item['target_type'] == 'template':
                from apps.prompts.models import PromptTemplate
                try:
                    tpl = PromptTemplate.objects.get(pk=item['target_id'])
                    item['title'] = tpl.name
                    item['description'] = tpl.description
                except PromptTemplate.DoesNotExist:
                    item['title'] = '已删除'
                    item['description'] = ''
        return Response({'code': 200, 'data': data})

    def post(self, request):
        target_type = request.data.get('target_type')
        target_id = request.data.get('target_id')
        if not target_type or not target_id:
            return Response({'code': 400, 'message': '参数缺失'}, status=status.HTTP_400_BAD_REQUEST)
        fav, created = Favorite.objects.get_or_create(
            user=request.user, target_type=target_type, target_id=target_id
        )
        if created:
            return Response({'code': 200, 'message': '收藏成功'})
        return Response({'code': 200, 'message': '已收藏'})

    def delete(self, request):
        target_type = request.data.get('target_type')
        target_id = request.data.get('target_id')
        Favorite.objects.filter(user=request.user, target_type=target_type, target_id=target_id).delete()
        return Response({'code': 200, 'message': '取消收藏成功'})
