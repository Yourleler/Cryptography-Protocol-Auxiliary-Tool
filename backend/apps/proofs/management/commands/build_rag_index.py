"""
Django管理命令：构建RAG向量索引
用法: python manage.py build_rag_index [--type cases|templates|all]
"""
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = '构建RAG向量检索索引（案例库/模板库）'

    def add_arguments(self, parser):
        parser.add_argument(
            '--type', type=str, default='all',
            choices=['cases', 'templates', 'all'],
            help='构建索引类型: cases(案例), templates(模板), all(全部)'
        )

    def handle(self, *args, **options):
        index_type = options['type']

        if index_type in ('cases', 'all'):
            self.stdout.write('正在构建案例向量索引...')
            from apps.proofs.rag_service import build_case_index
            count = build_case_index()
            self.stdout.write(self.style.SUCCESS(f'案例索引构建完成: {count} 条记录'))

        if index_type in ('templates', 'all'):
            self.stdout.write('正在构建模板向量索引...')
            from apps.proofs.rag_service import build_template_index
            count = build_template_index()
            self.stdout.write(self.style.SUCCESS(f'模板索引构建完成: {count} 条记录'))

        self.stdout.write(self.style.SUCCESS('RAG索引构建完成!'))
