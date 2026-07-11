import kagglehub
from huggingface_hub import whoami
from datasets import load_dataset, DownloadMode

meat_detection_url = "https://universe.roboflow.com/meat-detection/halalmeatdetection"

try:
    user = whoami()
    print(f"已登录为: {user['name']}")
except:
    print("未登录，请执行 huggingface-cli login")

# Download fruit and vegetable image recognition dataset
path = kagglehub.dataset_download("kritikseth/fruit-and-vegetable-image-recognition")

# Download fruit and vegetable concepts dataset
ds1 = load_dataset("mulsi/fruit-vegetable-concepts")

# 或者直接存 xlsx，避免 CSV 编码问题
# recipe dataset
recipe_dataset = load_dataset("Shengtao/recipe", split="train", download_mode=DownloadMode.FORCE_REDOWNLOAD)
recipe_dataset.to_pandas().to_excel("recipe.xlsx", index=False, engine="openpyxl")