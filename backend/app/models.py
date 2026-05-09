from sqlalchemy import Column, Integer, String, Float, Date, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Movie(Base):
    __tablename__ = "movies"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    genre = Column(String)
    release_year = Column(Integer)
    director = Column(String)
    budget_usd = Column(Float)
    language = Column(String)
    rating = Column(Float)

class Viewer(Base):
    __tablename__ = "viewers"
    id = Column(Integer, primary_key=True, index=True)
    age_group = Column(String)
    region = Column(String)
    city = Column(String)
    subscription_type = Column(String)
    device = Column(String)

class WatchActivity(Base):
    __tablename__ = "watch_activity"
    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"))
    viewer_id = Column(Integer, ForeignKey("viewers.id"))
    watch_date = Column(Date)
    watch_duration_mins = Column(Float)
    completion_rate = Column(Float)
    platform = Column(String)

class Review(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"))
    viewer_id = Column(Integer, ForeignKey("viewers.id"))
    rating = Column(Float)
    sentiment = Column(String)
    review_date = Column(Date)
    review_text = Column(Text)

class MarketingSpend(Base):
    __tablename__ = "marketing_spend"
    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"))
    channel = Column(String)
    spend_usd = Column(Float)
    campaign_date = Column(Date)
    impressions = Column(Integer)
    clicks = Column(Integer)

class RegionalPerformance(Base):
    __tablename__ = "regional_performance"
    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"))
    city = Column(String)
    region = Column(String)
    month = Column(String)
    views = Column(Integer)
    engagement_score = Column(Float)
    revenue_usd = Column(Float)