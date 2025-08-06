import os
import kagglehub
import shutil
from src.logger import get_logger
from src.custom_exception import CustomException
from config.data_ingestion_config import *

logger = get_logger(__name__)

class DataIngestion:
    
    def __init__(self, dataset_name: str, target_dir: str):
        self.dataset_name = dataset_name
        self.target_dir = target_dir

    def create_raw_dir(self):
        raw_dir = os.path.join(self.target_dir, "raw")
        if not os.path.exists(raw_dir):
            try:
                os.makedirs(raw_dir)
                logger.info(f"Created directory: {raw_dir}")
            except Exception as e:
                logger.error("Error while creating raw directory")
                raise CustomException("Failed to create raw dir", e)
        return raw_dir

    def extract_images_and_labels(self, dataset_path, output_dir):
        """
        Copies 'Images' and 'Labels' directories from dataset_path to output_dir.
        """
        try:
            if not os.path.isdir(dataset_path):
                raise CustomException("Provided dataset path is not a directory", None)

            images_folder = os.path.join(dataset_path, "Images")
            labels_folder = os.path.join(dataset_path, "Labels")

            output_images_path = os.path.join(output_dir, "images")
            output_labels_path = os.path.join(output_dir, "labels")

            os.makedirs(output_images_path, exist_ok=True)
            os.makedirs(output_labels_path, exist_ok=True)

            if os.path.exists(images_folder):
                shutil.copytree(images_folder, output_images_path, dirs_exist_ok=True)
                logger.info("Images folder copied.")
            else:
                raise CustomException(f"'Images' folder not found at: {images_folder}", None)

            if os.path.exists(labels_folder):
                shutil.copytree(labels_folder, output_labels_path, dirs_exist_ok=True)
                logger.info("Labels folder copied.")
            else:
                raise CustomException(f"'Labels' folder not found at: {labels_folder}", None)

        except Exception as e:
            raise CustomException("Error while extracting images and labels", e)

    def download_dataset(self, raw_dir: str):
        try:
            path = kagglehub.dataset_download(self.dataset_name)
            logger.info(f"Downloaded dataset to: {path}")
            self.extract_images_and_labels(path, raw_dir)
        except Exception as e:
            logger.error("Error while downloading dataset")
            raise CustomException("Error while downloading dataset", e)

    def run(self):
        try:
            raw_dir = self.create_raw_dir()
            self.download_dataset(raw_dir)
        except Exception as e:
            logger.error("Error in data ingestion pipeline")
            raise CustomException("Error in data ingestion pipeline", e)

# Entry point
if __name__ == "__main__":
    data_ingestion = DataIngestion(DATASET_NAME, TARGET_DIR)
    data_ingestion.run()
