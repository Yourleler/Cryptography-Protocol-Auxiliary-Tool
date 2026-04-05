from django.db import models
from apps.users.models import User


class CryptoDataset(models.Model):
    """密码学证明数据集"""
    SOURCE_CHOICES = (
        ('manual', '手动录入'),
        ('import', '文件导入'),
        ('crawl', '网络采集'),
        ('system', '系统内置'),
    )

    name = models.CharField('数据集名称', max_length=200)
    description = models.TextField('描述', blank=True, default='')
    source = models.CharField('来源', max_length=20, choices=SOURCE_CHOICES, default='manual')
    source_url = models.URLField('来源URL', blank=True, default='')
    creator = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='创建者')
    item_count = models.IntegerField('数据量', default=0)
    is_active = models.BooleanField('启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'crypto_datasets'
        verbose_name = '密码学数据集'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class DatasetItem(models.Model):
    """数据集样本：输入-输出对"""
    CATEGORY_CHOICES = (
        ('reduction', '规约证明'),
        ('simulation', '模拟证明'),
        ('game_based', '基于游戏的证明'),
        ('uc_proof', 'UC可组合证明'),
        ('zero_knowledge', '零知识证明'),
        ('signature', '签名方案证明'),
        ('encryption', '加密方案证明'),
        ('commitment', '承诺方案证明'),
        ('mpc', '多方计算证明'),
        ('other', '其他'),
    )

    dataset = models.ForeignKey(CryptoDataset, on_delete=models.CASCADE, related_name='items', verbose_name='数据集')
    title = models.CharField('标题', max_length=300, blank=True, default='')
    category = models.CharField('类别', max_length=30, choices=CATEGORY_CHOICES, default='other')
    instruction = models.TextField('指令/问题', help_text='作为模型输入的指令或问题')
    input_context = models.TextField('输入上下文', blank=True, default='', help_text='可选的额外上下文信息')
    output = models.TextField('期望输出', help_text='期望的证明输出')
    source_paper = models.CharField('来源论文', max_length=500, blank=True, default='')
    difficulty = models.IntegerField('难度(1-5)', default=3)
    quality_score = models.FloatField('质量分数', default=0)
    is_validated = models.BooleanField('已验证', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'dataset_items'
        verbose_name = '数据集样本'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.title or f'Sample-{self.id}'


class TrainingJob(models.Model):
    """模型训练任务"""
    STATUS_CHOICES = (
        ('pending', '待执行'),
        ('preparing', '数据准备中'),
        ('training', '训练中'),
        ('completed', '已完成'),
        ('failed', '失败'),
    )
    MODEL_TYPE_CHOICES = (
        ('embedding', 'Embedding微调'),
        ('lora', 'LoRA微调'),
    )

    name = models.CharField('任务名称', max_length=200)
    model_type = models.CharField('模型类型', max_length=20, choices=MODEL_TYPE_CHOICES, default='embedding')
    base_model = models.CharField('基座模型', max_length=200, default='paraphrase-multilingual-MiniLM-L12-v2')
    dataset = models.ForeignKey(CryptoDataset, on_delete=models.CASCADE, verbose_name='训练数据集')
    creator = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='创建者')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    epochs = models.IntegerField('训练轮数', default=3)
    batch_size = models.IntegerField('批次大小', default=16)
    learning_rate = models.FloatField('学习率', default=2e-5)
    train_samples = models.IntegerField('训练样本数', default=0)
    current_epoch = models.IntegerField('当前轮数', default=0)
    train_loss = models.FloatField('训练Loss', default=0)
    eval_score = models.FloatField('评估分数', default=0)
    output_dir = models.CharField('输出目录', max_length=500, blank=True, default='')
    error_message = models.TextField('错误信息', blank=True, default='')
    started_at = models.DateTimeField('开始时间', null=True, blank=True)
    finished_at = models.DateTimeField('完成时间', null=True, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'training_jobs'
        verbose_name = '训练任务'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.name

# Create your models here.
