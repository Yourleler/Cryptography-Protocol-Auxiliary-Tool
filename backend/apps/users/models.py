from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = (
        ('user', '研究者/学习者'),
        ('developer', '工具开发者'),
        ('admin', '系统管理员'),
    )
    STATUS_CHOICES = (
        ('active', '正常'),
        ('disabled', '禁用'),
    )

    email = models.EmailField('邮箱', max_length=191, unique=True)
    role = models.CharField('角色', max_length=20, choices=ROLE_CHOICES, default='user')
    avatar = models.ImageField('头像', upload_to='avatars/', blank=True, null=True)
    phone = models.CharField('手机号', max_length=20, blank=True, default='')
    bio = models.TextField('个人简介', blank=True, default='')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'users'
        verbose_name = '用户'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.username


class DeveloperApplication(models.Model):
    STATUS_CHOICES = (
        ('pending', '待审核'),
        ('approved', '已通过'),
        ('rejected', '已拒绝'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='dev_applications', verbose_name='申请用户')
    qualification = models.TextField('开发资质描述')
    attachment = models.FileField('资质附件', upload_to='dev_applications/', blank=True, null=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_applications', verbose_name='审核人')
    review_comment = models.TextField('审核意见', blank=True, default='')
    reviewed_at = models.DateTimeField('审核时间', null=True, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'developer_applications'
        verbose_name = '开发者申请'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.user.username} - {self.get_status_display()}'
