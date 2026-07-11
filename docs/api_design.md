Search pipline
用户搜索
  -> FastAPI router
  -> SearchService
  -> E5Embedder 把 query 转向量
  -> SearchRepository 查 recipe_embeddings
  -> 返回 recipes

用户上传 recipe
  -> Recipes router
  -> RecipeService
  -> RecipeRepository 插入 recipes
  -> E5Embedder 生成 recipe embedding
  -> EmbeddingRepository 写入 recipe_embeddings

用户行为记录
  -> User router / Search router / Recipe router
  -> UserEventRepository 写入 user_events
  -> 以后推荐功能读取这些记录