from django.db import models
from apps.users.models import User


class AuditLog(models.Model):
    operator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='操作人')
    action = models.CharField('操作', max_length=100)
    target_type = models.CharField('目标类型', max_length=50)
    target_id = models.IntegerField('目标ID', null=True, blank=True)
    detail = models.TextField('详情', blank=True, default='')
    ip_address = models.CharField('IP地址', max_length=50, blank=True, default='')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'audit_logs'
        verbose_name = '审计日志'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.operator} - {self.action}'
