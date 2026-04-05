from django.db import models
from apps.users.models import User


class PromptTemplate(models.Model):
    PROOF_TYPE_CHOICES = (
        ('reduction', '规约证明'),
        ('composable', '可组合安全证明'),
        ('general', '通用'),
    )
    STATUS_CHOICES = (
        ('draft', '草稿'),
        ('pending', '待审核'),
        ('approved', '已通过'),
        ('rejected', '已拒绝'),
    )

    name = models.CharField('模板名称', max_length=200)
    description = models.TextField('模板描述')
    content = models.TextField('模板内容')
    proof_type = models.CharField('证明类型', max_length=20, choices=PROOF_TYPE_CHOICES)
    category = models.CharField('分类', max_length=50, blank=True, default='')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='templates', verbose_name='作者')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    usage_count = models.IntegerField('使用次数', default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'prompt_templates'
        verbose_name = '提示词模板'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class TemplateEvaluation(models.Model):
    template = models.ForeignKey(PromptTemplate, on_delete=models.CASCADE, related_name='evaluations', verbose_name='模板')
    evaluator = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='评估人')
    score = models.IntegerField('评分', default=0)
    accuracy_rate = models.FloatField('准确率', default=0)
    comment = models.TextField('评估意见', blank=True, default='')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'template_evaluations'
        verbose_name = '模板评估'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.template.name} - {self.score}'
