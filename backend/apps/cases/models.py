from django.db import models
from apps.users.models import User


class ProofCase(models.Model):
    PROOF_TYPE_CHOICES = (
        ('reduction', '规约证明'),
        ('composable', '可组合安全证明'),
    )
    STATUS_CHOICES = (
        ('draft', '草稿'),
        ('pending', '待审核'),
        ('approved', '已通过'),
        ('rejected', '已拒绝'),
    )

    title = models.CharField('标题', max_length=200)
    description = models.TextField('描述')
    content = models.TextField('证明内容')
    proof_type = models.CharField('证明类型', max_length=20, choices=PROOF_TYPE_CHOICES)
    background = models.TextField('证明背景', blank=True, default='')
    logic_framework = models.TextField('逻辑框架', blank=True, default='')
    applicable_scenario = models.TextField('适用场景', blank=True, default='')
    key_points = models.TextField('逻辑要点', blank=True, default='')
    cover_image = models.ImageField('封面图片', upload_to='cases/covers/', blank=True, null=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cases', verbose_name='作者')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    view_count = models.IntegerField('浏览量', default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'proof_cases'
        verbose_name = '证明案例'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Favorite(models.Model):
    TARGET_TYPE_CHOICES = (
        ('case', '案例'),
        ('template', '模板'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites', verbose_name='用户')
    target_type = models.CharField('收藏类型', max_length=20, choices=TARGET_TYPE_CHOICES)
    target_id = models.IntegerField('目标ID')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'favorites'
        verbose_name = '收藏'
        verbose_name_plural = verbose_name
        unique_together = ['user', 'target_type', 'target_id']

    def __str__(self):
        return f'{self.user.username} - {self.target_type}:{self.target_id}'
