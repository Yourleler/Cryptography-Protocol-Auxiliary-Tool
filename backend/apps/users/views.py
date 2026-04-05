from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from apps.users.models import User, DeveloperApplication
from apps.users.serializers import (
    RegisterSerializer, LoginSerializer, UserSerializer,
    UserAdminSerializer, ChangePasswordSerializer, DeveloperApplicationSerializer
)
from apps.users.authentication import generate_jwt_token
from apps.system.utils import log_action


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token = generate_jwt_token(user)
        return Response({
            'code': 200,
            'message': '注册成功',
            'data': {'token': token, 'user': UserSerializer(user).data}
        })


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        user = authenticate(username=username, password=password)
        if not user:
            user_qs = User.objects.filter(email=username).first()
            if user_qs:
                user = authenticate(username=user_qs.username, password=password)
        if not user:
            return Response({'code': 400, 'message': '用户名或密码错误'}, status=status.HTTP_400_BAD_REQUEST)
        if user.status == 'disabled':
            return Response({'code': 403, 'message': '账号已被禁用'}, status=status.HTTP_403_FORBIDDEN)
        token = generate_jwt_token(user)
        log_action(user, '用户登录', 'user', user.id, f'{user.username} 登录系统', request)
        return Response({
            'code': 200,
            'message': '登录成功',
            'data': {'token': token, 'user': UserSerializer(user).data}
        })


class ProfileView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request):
        return Response({'code': 200, 'data': UserSerializer(request.user).data})

    def put(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'code': 200, 'message': '更新成功', 'data': serializer.data})


class AvatarUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        avatar = request.FILES.get('avatar')
        if not avatar:
            return Response({'code': 400, 'message': '请上传头像文件'}, status=status.HTTP_400_BAD_REQUEST)
        request.user.avatar = avatar
        request.user.save()
        return Response({'code': 200, 'message': '头像更新成功', 'data': {'avatar': request.user.avatar.url}})


class ChangePasswordView(APIView):
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.check_password(serializer.validated_data['old_password']):
            return Response({'code': 400, 'message': '原密码错误'}, status=status.HTTP_400_BAD_REQUEST)
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        return Response({'code': 200, 'message': '密码修改成功'})


class DeveloperApplyView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        if request.user.role == 'developer':
            return Response({'code': 400, 'message': '您已是开发者'}, status=status.HTTP_400_BAD_REQUEST)
        pending = DeveloperApplication.objects.filter(user=request.user, status='pending').exists()
        if pending:
            return Response({'code': 400, 'message': '您已有待审核的申请'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = DeveloperApplicationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response({'code': 200, 'message': '申请已提交'})

    def get(self, request):
        apps = DeveloperApplication.objects.filter(user=request.user).order_by('-created_at')
        serializer = DeveloperApplicationSerializer(apps, many=True)
        return Response({'code': 200, 'data': serializer.data})


class UserManageView(APIView):
    def get(self, request):
        if request.user.role != 'admin':
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        role = request.query_params.get('role', '')
        status_filter = request.query_params.get('status', '')
        keyword = request.query_params.get('keyword', '')
        users = User.objects.all().order_by('-date_joined')
        if role:
            users = users.filter(role=role)
        if status_filter:
            users = users.filter(status=status_filter)
        if keyword:
            users = users.filter(username__icontains=keyword) | users.filter(email__icontains=keyword)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 10))
        total = users.count()
        users = users[(page - 1) * page_size:page * page_size]
        serializer = UserAdminSerializer(users, many=True)
        return Response({'code': 200, 'data': {'list': serializer.data, 'total': total}})


class UserStatusView(APIView):
    def put(self, request, pk):
        if request.user.role != 'admin':
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({'code': 404, 'message': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get('status')
        if new_status in ['active', 'disabled']:
            user.status = new_status
            user.save()
            label = '启用' if new_status == 'active' else '禁用'
            log_action(request.user, f'{label}用户', 'user', pk, f'{label}用户 {user.username}', request)
            return Response({'code': 200, 'message': '状态更新成功'})
        return Response({'code': 400, 'message': '无效状态'}, status=status.HTTP_400_BAD_REQUEST)


class DevApplicationManageView(APIView):
    def get(self, request):
        if request.user.role != 'admin':
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        status_filter = request.query_params.get('status', '')
        apps = DeveloperApplication.objects.all().order_by('-created_at')
        if status_filter:
            apps = apps.filter(status=status_filter)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 10))
        total = apps.count()
        apps = apps[(page - 1) * page_size:page * page_size]
        serializer = DeveloperApplicationSerializer(apps, many=True)
        return Response({'code': 200, 'data': {'list': serializer.data, 'total': total}})

    def put(self, request, pk):
        if request.user.role != 'admin':
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        try:
            app = DeveloperApplication.objects.get(pk=pk)
        except DeveloperApplication.DoesNotExist:
            return Response({'code': 404, 'message': '申请不存在'}, status=status.HTTP_404_NOT_FOUND)
        action = request.data.get('action')
        comment = request.data.get('comment', '')
        if action == 'approve':
            app.status = 'approved'
            app.user.role = 'developer'
            app.user.save()
        elif action == 'reject':
            app.status = 'rejected'
        else:
            return Response({'code': 400, 'message': '无效操作'}, status=status.HTTP_400_BAD_REQUEST)
        app.reviewed_by = request.user
        app.review_comment = comment
        app.reviewed_at = timezone.now()
        app.save()
        label = '通过' if action == 'approve' else '拒绝'
        log_action(request.user, f'{label}开发者申请', 'developer_application', pk, f'{label} {app.user.username} 的开发者申请', request)
        return Response({'code': 200, 'message': '审核完成'})
