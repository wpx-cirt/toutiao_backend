from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String, Index, Text, ForeignKey

from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column
class Base(DeclarativeBase):
    created_at:Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now(),
        comment="创建时间"
    )
    updated_at:Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now(),onupdate=datetime.now(),
        comment="更新时间"
    )
# 新闻分类
class Category(Base):
    __tablename__ = "news_category"

    id:Mapped[int] = mapped_column(
        Integer ,
        primary_key=True,
        autoincrement=True,
        comment="分类id"
    )
    name:Mapped[str] = mapped_column(
        String(50),
        unique=True, #唯一
        comment="分类名称",
        nullable=False #不能为空
    )
    sort_order:Mapped[int] = mapped_column(
        Integer,
        comment="排序",
        default=0,
        nullable=False
    )

class News(Base):
    __tablename__ = "news"

    # 创建索引: 提升查询速度
    #因为分类id和发布时间是高频查询,将分类id和发布时间建立索引,提升查询速度
    #第一个参数是索引名称,第二个参数是索引字段
    __table_args__ = (
        Index('fk_news_category_idx', 'category_id'), #高频查询
        Index('idx_publish_time',  'publish_time') #按照时间排序,也是重要的
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="新闻ID")
    title: Mapped[str] = mapped_column(String(255), nullable=False, comment="新闻标题")
    description: Mapped[Optional[str]] = mapped_column(String(500), comment="新闻简介")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="新闻内容")
    image: Mapped[Optional[str]] = mapped_column(String(255), comment="封面图片URL")
    author: Mapped[Optional[str]] = mapped_column(String(50), comment="作者")
    category_id: Mapped[int] = mapped_column(Integer, ForeignKey('news_category.id'), nullable=False)
    views: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="浏览量")
    publish_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="发布时间")


    def __repr__(self): # 打印对象的具体信息
        return f"<Category(id={self.id}, name={self.name}, sort_order={self.sort_order})>"