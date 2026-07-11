from abc import ABC, abstractmethod
from pathlib import Path

from backend_py.coreengine.basemodel.recipemodel import RecipeModel
from backend_py.coreengine.basemodel.usermodel import UserModel, UserEventModel

class RecipeRepository(ABC):
    @abstractmethod
    def import_clean_recipe(self, csv_path: Path):
        pass

    @abstractmethod
    def get_recipe_by_id(self, recipe_id: int):
        pass

    @abstractmethod
    def upload_recipe(self, recipe: dict):
        pass

    @abstractmethod
    def to_recipe_model(self, data: dict) -> RecipeModel:
        pass

    @abstractmethod
    def to_recipe_dict(self, recipe_model: RecipeModel) -> dict:
        pass

class SearchRepository(ABC):
    @abstractmethod
    def search_by_vector(self,
        query_vector: list[float],
        model_name: str,
        top_k: int = 10,
    ) -> list[dict]:
        pass

class UserRepository(ABC):
    @abstractmethod
    def get_user_by_id(self, user_id: int) -> UserModel:
        pass

    @abstractmethod
    def create_user(self, user: UserModel) -> UserModel:
        pass

    @abstractmethod
    def update_user(self, user: UserModel) -> UserModel:
        pass

    @abstractmethod
    def record_user_event(self, user_event: UserEventModel) -> UserEventModel:
        pass

    @abstractmethod
    def to_user_dict(self, user_model: UserModel) -> dict:
        pass

    @abstractmethod
    def to_user_model(self, data: dict) -> UserModel:
        pass

    @abstractmethod
    def to_user_event_dict(self, user_event: UserEventModel) -> dict:
        pass

    @abstractmethod
    def to_user_event_model(self, data: dict) -> UserEventModel:
        pass

class EmbeddingRepository(ABC):
    @abstractmethod
    def build_recipe_embedding(self, recipe_id: int):
        pass