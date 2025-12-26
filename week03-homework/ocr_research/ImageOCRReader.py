from typing import List, Optional, Any, Dict
import os
from pathlib import Path
import logging
import numpy as np

try:
    from paddleocr import PaddleOCR
except ImportError:
    raise ImportError("请安装 PaddleOCR: pip install paddleocr")

from llama_index.core.readers.base import BaseReader
from llama_index.core.schema import Document

logger = logging.getLogger(__name__)


class ImageOCRReader(BaseReader):
    """
    基于 PaddleOCR 的图像文字识别读取器

    将包含文字的图像文件转换为 LlamaIndex Document 对象
    支持多种图像格式：jpg, jpeg, png, bmp, tiff
    """

    def __init__(
            self,
            use_angle_cls: bool = True,
            use_gpu: bool = False,
            lang: str = 'ch',
            show_log: bool = True,
            confidence_threshold: float = 0.5,
            **kwargs: Any
    ):
        """
        初始化 ImageOCR 读取器

        Args:
            use_angle_cls: 是否使用角度分类器
            use_gpu: 是否使用 GPU 加速
            lang: 语言类型，支持 'ch'(中英文), 'en'(英文), 'japan', 'korean' 等
            show_log: 是否显示 PaddleOCR 日志
            confidence_threshold: 置信度阈值，低于此值的识别结果将被过滤
            **kwargs: 传递给 PaddleOCR 的其他参数
        """
        super().__init__()

        self.use_angle_cls = use_angle_cls
        self.use_gpu = use_gpu
        self.lang = lang
        self.show_log = show_log
        self.confidence_threshold = confidence_threshold

        # 初始化 PaddleOCR
        try:
            self.ocr = PaddleOCR(
                use_angle_cls=use_angle_cls,
                use_gpu=use_gpu,
                lang=lang,
                show_log=show_log,
                **kwargs
            )
        except Exception as e:
            logger.error(f"PaddleOCR 初始化失败: {e}")
            raise

    def load_data(
            self,
            file_path: str,
            extra_info: Optional[Dict[str, Any]] = None,
            include_coordinates: bool = False,
            sort_by_position: bool = True
    ) -> List[Document]:
        """
        从图像文件中提取文字并创建 Document

        Args:
            file_path: 图像文件路径
            extra_info: 额外的元数据信息
            include_coordinates: 是否在元数据中包含文字坐标信息
            sort_by_position: 是否按位置对文字进行排序（从上到下，从左到右）

        Returns:
            包含提取文字的 Document 列表
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"图像文件不存在: {file_path}")

        # 验证文件格式
        supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
        file_extension = Path(file_path).suffix.lower()
        if file_extension not in supported_formats:
            raise ValueError(
                f"不支持的图像格式: {file_extension}. "
                f"支持的格式: {', '.join(supported_formats)}"
            )

        try:
            # 使用 PaddleOCR 进行文字识别
            logger.info(f"开始处理图像: {file_path}")
            results = self.ocr.ocr(file_path, cls=self.use_angle_cls)

            if not results or not results[0]:
                logger.warning(f"未在图像中检测到文字: {file_path}")
                return []

            # 处理 OCR 结果
            ocr_data = results[0]
            text_blocks = self._process_ocr_results(
                ocr_data,
                include_coordinates,
                sort_by_position
            )

            if not text_blocks:
                logger.warning(f"未找到符合置信度阈值的文字: {file_path}")
                return []

            # 组合所有文字
            full_text = '\n'.join([block['text'] for block in text_blocks])

            # 创建元数据
            metadata = {
                'file_path': file_path,
                'file_name': Path(file_path).name,
                'file_size': os.path.getsize(file_path),
                'total_text_blocks': len(text_blocks),
                'average_confidence':  round(np.mean([block['confidence'] for block in text_blocks])),
                'ocr_engine': 'PaddleOCR',
                'language': self.lang
            }

            # 添加用户提供的额外信息
            if extra_info:
                metadata.update(extra_info)

            # 如果需要，添加坐标信息
            if include_coordinates:
                metadata['text_blocks'] = text_blocks

            # 创建 Document
            document = Document(
                text=full_text,
                metadata=metadata,
                id_=f"image_ocr_{Path(file_path).stem}"
            )

            logger.info(f"成功提取 {len(text_blocks)} 个文字块，总字符数: {len(full_text)}")
            return [document]

        except Exception as e:
            logger.error(f"处理图像时发生错误 {file_path}: {e}")
            raise

    def _process_ocr_results(
            self,
            ocr_data: List,
            include_coordinates: bool,
            sort_by_position: bool
    ) -> List[Dict[str, Any]]:
        """
        处理 OCR 原始结果

        Args:
            ocr_data: PaddleOCR 返回的原始数据
            include_coordinates: 是否包含坐标信息
            sort_by_position: 是否按位置排序

        Returns:
            处理后的文字块列表
        """
        text_blocks = []

        for item in ocr_data:
            if len(item) != 2:
                continue

            coordinates, (text, confidence) = item

            # 过滤低置信度的结果
            if confidence < self.confidence_threshold:
                continue

            # 清理文字内容
            text = text.strip()
            if not text:
                continue

            block_info = {
                'text': text,
                'confidence': confidence
            }

            if include_coordinates:
                # 计算边界框信息
                coords_array = np.array(coordinates)
                min_x, min_y = coords_array.min(axis=0)
                max_x, max_y = coords_array.max(axis=0)

                block_info.update({
                    'coordinates': coordinates,
                    'bbox': {
                        'min_x': float(min_x),
                        'min_y': float(min_y),
                        'max_x': float(max_x),
                        'max_y': float(max_y),
                        'width': float(max_x - min_x),
                        'height': float(max_y - min_y)
                    },
                    'center_x': float((min_x + max_x) / 2),
                    'center_y': float((min_y + max_y) / 2)
                })

            text_blocks.append(block_info)

        # 按位置排序（从上到下，从左到右）
        if sort_by_position and include_coordinates:
            text_blocks.sort(key=lambda x: (x['center_y'], x['center_x']))
        elif sort_by_position and not include_coordinates:
            # 如果不包含坐标但需要排序，重新计算坐标用于排序
            for i, item in enumerate(ocr_data):
                if i < len(text_blocks):
                    coordinates = item[0]
                    coords_array = np.array(coordinates)
                    center_y = coords_array[:, 1].mean()
                    center_x = coords_array[:, 0].mean()
                    text_blocks[i]['_sort_y'] = center_y
                    text_blocks[i]['_sort_x'] = center_x

            text_blocks.sort(key=lambda x: (x.get('_sort_y', 0), x.get('_sort_x', 0)))

            # 清理排序用的临时字段
            for block in text_blocks:
                block.pop('_sort_y', None)
                block.pop('_sort_x', None)

        return text_blocks

    def load_data_from_directory(
            self,
            directory_path: str,
            recursive: bool = False,
            extra_info: Optional[Dict[str, Any]] = None,
            **kwargs: Any
    ) -> List[Document]:
        """
        批量处理目录中的图像文件

        Args:
            directory_path: 目录路径
            recursive: 是否递归处理子目录
            extra_info: 额外的元数据信息
            **kwargs: 传递给 load_data 的其他参数

        Returns:
            Document 列表
        """
        if not os.path.isdir(directory_path):
            raise NotADirectoryError(f"目录不存在: {directory_path}")

        supported_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
        documents = []

        # 获取文件列表
        if recursive:
            pattern = "**/*"
        else:
            pattern = "*"

        directory = Path(directory_path)

        for file_path in directory.glob(pattern):
            if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
                try:
                    # 为每个文件添加特定的元数据
                    file_extra_info = extra_info.copy() if extra_info else {}
                    file_extra_info['source_directory'] = str(directory_path)
                    file_extra_info['relative_path'] = str(file_path.relative_to(directory))

                    docs = self.load_data(
                        str(file_path),
                        extra_info=file_extra_info,
                        **kwargs
                    )
                    documents.extend(docs)

                except Exception as e:
                    logger.error(f"处理文件失败 {file_path}: {e}")
                    continue

        logger.info(f"成功处理 {len(documents)} 个图像文件")
        return documents