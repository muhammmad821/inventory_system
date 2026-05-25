from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.database.connection import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False, index=True)

    sku = Column(String, unique=True, nullable=False, index=True)

    price = Column(Float, nullable=False)

    quantity = Column(Integer, default=0)

    low_stock_threshold = Column(Integer, default=5)

    category_id = Column(Integer, ForeignKey("categories.id"))

    # relationships
    category = relationship("Category", back_populates="products")
    stock_entries = relationship("StockEntry", back_populates="product")