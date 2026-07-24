from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, func, update
from sqlalchemy.dialects.postgresql import json
from sqlalchemy.ext.asyncio import AsyncSession, result

from cache.news_cache import get_cached_categories, set_cache_categories, get_cached_news_list, set_cache_news_list
from models.news import Category, News
from schemas.base import NewsItemBase


async def get_categories(db:AsyncSession,skip: int = 0, limit: int = 100):
    #先尝试从缓存获取
    cached_categories = await get_cached_categories()
    if cached_categories:
        return cached_categories

    stmt = select(Category).offset(skip).limit(limit)
    results = await db.execute(stmt)
    categories = results.scalars().all()

    #写入缓存
    if categories:
        categories = jsonable_encoder(categories)
        await set_cache_categories(categories)

    #返回数据
    return categories



async def get_news_list(db:AsyncSession,category_id: int,skip: int = 0, limit: int = 10):
    #先从缓存获取
    page = skip // limit+1
    cached_list = await get_cached_news_list(category_id, page, limit)#(缓存数据json格式)
    if cached_list:
        return [News(**item) for item in cached_list]#(转换成orm格式)

    #查询指定分类的新闻
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    results = await db.execute(stmt)
    news_list = results.scalars().all()

    #写入缓存
    if news_list:
        #先把orm转换成字典才能存
        #orm转场pydantic再转为字典
        #不使用别名，保持python风格，因为Redis数据是给后端用的
        news_data = [NewsItemBase.model_validate(item).model_dump(mode="json",by_alias=False) for item in news_list]
        await set_cache_news_list(category_id,page,limit,news_data)
    return news_list

async def get_news_count(db:AsyncSession,category_id: int):
    #指定分类的数量
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()#只能有一个否则报错


async def get_news_detail(db:AsyncSession,news_id: int):
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def increase_news_views(db:AsyncSession,news_id: int):
    stmt = update(News).where(News.id == news_id).values(views=News.views + 1)
    result = await db.execute(stmt)
    await db.commit()

    return result.rowcount > 0


async def get_related_news(db:AsyncSession,news_id: int,category_id: int,limit: int = 5):
    stmt = select(News).where(
        News.category_id == category_id,
        News.id != news_id
    ).order_by(
        News.views.desc(),
        News.publish_time.desc()
    ).limit(limit)
    results = await db.execute(stmt)
    #return results.scalars().all()
    related_news = results.scalars().all()
    #列表推导式，返回核心数据
    return [{
        "id": news_detail.id,
        "title": news_detail.title,
        "content": news_detail.content,
        "image": news_detail.image,
        "author": news_detail.author,
        "publish_time": news_detail.publish_time,
        "category_Id": news_detail.category_id,
        "views": news_detail.views,
    } for news_detail in related_news]
