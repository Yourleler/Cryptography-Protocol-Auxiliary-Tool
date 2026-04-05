from django.db import models
from apps.users.models import User
from apps.prompts.models import PromptTemplate


class ProofGeneration(models.Model):
    STATUS_CHOICES = (
        ('processing', '生成中'),
        ('completed', '已完成'),
        ('failed', '失败'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='proof_generations', verbose_name='用户')
    input_text = models.TextField('输入文本')
    output_text = models.TextField('输出文本', blank=True, default='')
    prompt_template = models.ForeignKey(PromptTemplate, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='使用的模板')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='processing')
    model_name = models.CharField('模型名称', max_length=100, default='ERNIE-Bot-4')
    token_count = models.IntegerField('Token数', default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'proof_generations'
        verbose_name = '证明生成记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.created_at}'


class ProofValidation(models.Model):
    RESULT_CHOICES = (
        ('pass', '通过'),
        ('has_issues', '存在问题'),
        ('failed', '校验失败'),
    )

    proof_generation = models.ForeignKey(ProofGeneration, on_delete=models.CASCADE, related_name='validations', verbose_name='证明生成')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    input_proof = models.TextField('输入的证明步骤')
    issues_found = models.TextField('发现的问题', blank=True, default='')
    suggestions = models.TextField('改进建议', blank=True, default='')
    result = models.CharField('校验结果', max_length=20, choices=RESULT_CHOICES, default='pass')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'proof_validations'
        verbose_name = '证明校验记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.get_result_display()}'
