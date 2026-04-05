import logging
import threading
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db import close_old_connections

from .models import CryptoDataset, DatasetItem, TrainingJob
from .serializers import CryptoDatasetSerializer, DatasetItemSerializer, TrainingJobSerializer

logger = logging.getLogger(__name__)


class DatasetListView(APIView):
    def get(self, request):
        datasets = CryptoDataset.objects.all()
        return Response({'code': 200, 'data': CryptoDatasetSerializer(datasets, many=True).data})

    def post(self, request):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        ser = CryptoDatasetSerializer(data=request.data)
        if ser.is_valid():
            ds = ser.save(creator=request.user)
            return Response({'code': 200, 'data': CryptoDatasetSerializer(ds).data})
        return Response({'code': 400, 'message': ser.errors}, status=status.HTTP_400_BAD_REQUEST)


class DatasetDetailView(APIView):
    def get(self, request, pk):
        try:
            ds = CryptoDataset.objects.get(pk=pk)
        except CryptoDataset.DoesNotExist:
            return Response({'code': 404, 'message': '不存在'}, status=status.HTTP_404_NOT_FOUND)
        items = DatasetItem.objects.filter(dataset=ds)
        return Response({'code': 200, 'data': {
            'dataset': CryptoDatasetSerializer(ds).data,
            'items': DatasetItemSerializer(items, many=True).data
        }})

    def delete(self, request, pk):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        try:
            CryptoDataset.objects.get(pk=pk).delete()
            return Response({'code': 200, 'message': '删除成功'})
        except CryptoDataset.DoesNotExist:
            return Response({'code': 404, 'message': '不存在'}, status=status.HTTP_404_NOT_FOUND)


class DatasetItemView(APIView):
    def post(self, request, pk):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        try:
            ds = CryptoDataset.objects.get(pk=pk)
        except CryptoDataset.DoesNotExist:
            return Response({'code': 404, 'message': '数据集不存在'}, status=status.HTTP_404_NOT_FOUND)
        data = request.data.copy()
        data['dataset'] = pk
        ser = DatasetItemSerializer(data=data)
        if ser.is_valid():
            ser.save()
            ds.item_count = DatasetItem.objects.filter(dataset=ds).count()
            ds.save(update_fields=['item_count'])
            return Response({'code': 200, 'data': ser.data})
        return Response({'code': 400, 'message': ser.errors}, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, pk, item_id=None):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        try:
            item = DatasetItem.objects.get(pk=item_id, dataset_id=pk)
        except DatasetItem.DoesNotExist:
            return Response({'code': 404, 'message': '不存在'}, status=status.HTTP_404_NOT_FOUND)
        for field in ['title', 'category', 'instruction', 'input_context', 'output', 'source_paper', 'difficulty']:
            if field in request.data:
                setattr(item, field, request.data[field])
        item.save()
        return Response({'code': 200, 'data': DatasetItemSerializer(item).data})

    def delete(self, request, pk, item_id=None):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        try:
            item = DatasetItem.objects.get(pk=item_id, dataset_id=pk)
            item.delete()
            ds = CryptoDataset.objects.get(pk=pk)
            ds.item_count = DatasetItem.objects.filter(dataset=ds).count()
            ds.save(update_fields=['item_count'])
            return Response({'code': 200, 'message': '删除成功'})
        except DatasetItem.DoesNotExist:
            return Response({'code': 404, 'message': '不存在'}, status=status.HTTP_404_NOT_FOUND)


class DatasetImportView(APIView):
    def post(self, request, pk):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        try:
            ds = CryptoDataset.objects.get(pk=pk)
        except CryptoDataset.DoesNotExist:
            return Response({'code': 404, 'message': '数据集不存在'}, status=status.HTTP_404_NOT_FOUND)
        items_data = request.data.get('items', [])
        if not items_data:
            return Response({'code': 400, 'message': '无数据'}, status=status.HTTP_400_BAD_REQUEST)
        created = 0
        for d in items_data:
            try:
                DatasetItem.objects.create(
                    dataset=ds, title=d.get('title', ''), category=d.get('category', 'other'),
                    instruction=d.get('instruction', ''), input_context=d.get('input_context', ''),
                    output=d.get('output', ''), source_paper=d.get('source_paper', ''),
                    difficulty=d.get('difficulty', 3),
                )
                created += 1
            except Exception as e:
                logger.warning(f'导入样本失败: {e}')
        ds.item_count = DatasetItem.objects.filter(dataset=ds).count()
        ds.save(update_fields=['item_count'])
        return Response({'code': 200, 'message': f'成功导入 {created} 条', 'data': {'imported': created}})


class DatasetSeedView(APIView):
    def post(self, request, pk):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        try:
            ds = CryptoDataset.objects.get(pk=pk)
        except CryptoDataset.DoesNotExist:
            return Response({'code': 404, 'message': '数据集不存在'}, status=status.HTTP_404_NOT_FOUND)
        from .seed_data import get_seed_data
        seed = get_seed_data()
        created = 0
        for item in seed:
            DatasetItem.objects.create(dataset=ds, **item)
            created += 1
        ds.item_count = DatasetItem.objects.filter(dataset=ds).count()
        ds.save(update_fields=['item_count'])
        return Response({'code': 200, 'message': f'已填充 {created} 条种子数据'})


class TrainingJobListView(APIView):
    def get(self, request):
        jobs = TrainingJob.objects.all()
        return Response({'code': 200, 'data': TrainingJobSerializer(jobs, many=True).data})

    def post(self, request):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        ser = TrainingJobSerializer(data=request.data)
        if ser.is_valid():
            job = ser.save(creator=request.user)
            return Response({'code': 200, 'data': TrainingJobSerializer(job).data})
        return Response({'code': 400, 'message': ser.errors}, status=status.HTTP_400_BAD_REQUEST)


class TrainingJobDetailView(APIView):
    def get(self, request, pk):
        try:
            job = TrainingJob.objects.get(pk=pk)
        except TrainingJob.DoesNotExist:
            return Response({'code': 404, 'message': '不存在'}, status=status.HTTP_404_NOT_FOUND)
        return Response({'code': 200, 'data': TrainingJobSerializer(job).data})

    def delete(self, request, pk):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        try:
            TrainingJob.objects.get(pk=pk).delete()
            return Response({'code': 200, 'message': '删除成功'})
        except TrainingJob.DoesNotExist:
            return Response({'code': 404, 'message': '不存在'}, status=status.HTTP_404_NOT_FOUND)


class TrainingJobStartView(APIView):
    def post(self, request, pk):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        try:
            job = TrainingJob.objects.get(pk=pk)
        except TrainingJob.DoesNotExist:
            return Response({'code': 404, 'message': '不存在'}, status=status.HTTP_404_NOT_FOUND)
        if job.status in ['training', 'preparing']:
            return Response({'code': 400, 'message': '任务正在执行中'}, status=status.HTTP_400_BAD_REQUEST)
        items_count = DatasetItem.objects.filter(dataset=job.dataset).count()
        if items_count < 5:
            return Response({'code': 400, 'message': f'样本不足（当前{items_count}条，至少5条）'}, status=status.HTTP_400_BAD_REQUEST)
        job.status = 'preparing'
        job.save(update_fields=['status'])
        thread = threading.Thread(target=_run_training, args=(job.id,), daemon=True)
        thread.start()
        return Response({'code': 200, 'message': '训练任务已启动'})


def _run_training(job_id):
    from .training_service import run_embedding_training
    try:
        close_old_connections()
        job = TrainingJob.objects.get(pk=job_id)
        run_embedding_training(job)
    except Exception as e:
        logger.error(f'训练异常: {e}', exc_info=True)
        try:
            close_old_connections()
            job = TrainingJob.objects.get(pk=job_id)
            job.status = 'failed'
            job.error_message = str(e)
            job.save()
        except Exception:
            pass
    finally:
        close_old_connections()
