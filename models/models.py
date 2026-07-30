from datetime import datetime, date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.orm import Base
from sqlalchemy import (
    Integer,
    String,
    Boolean,
    ForeignKey,
    Float,
    DateTime,
    Date,
    Numeric,
    UniqueConstraint,
    func,
)

class PredictionHistory(Base):
    __tablename__ = "prediction_history"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    station_id: Mapped[int] = mapped_column(
        ForeignKey("subway_station.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    predict_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    hour: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    predicted_count: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    congestion_level: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    congestion_ratio: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    model_version: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=False,
        index=True,
    )

class Suggestion(Base):
    __tablename__ = "suggestion"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
    )

    station_id: Mapped[int] = mapped_column(
        ForeignKey("subway_station.id", ondelete="CASCADE"),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        String(1000),
        nullable=False,
    )

    suggestion_time: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="처리전",
        server_default="처리전",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

class SubwayStation(Base):
    __tablename__ = "subway_station"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    station_name: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
    )

    line: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    lat: Mapped[float] = mapped_column(
        Numeric(10, 7),
        nullable=False,
    )

    lng: Mapped[float] = mapped_column(
        Numeric(10, 7),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

class Holiday(Base):
    __tablename__ = "holidays"

    holiday_date: Mapped[date] = mapped_column(
        Date,
        primary_key=True,
    )

    holiday_name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    role: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        default="user",
        server_default="user",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="1",
    )

    last_login_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

class FavoriteStation(Base):
    __tablename__ = "favorite_station"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
    )

    station_id: Mapped[int] = mapped_column(
        ForeignKey("subway_station.id", ondelete="CASCADE"),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "station_id",
            name="uq_favorite_user_station",
        ),
    )

class SubwayHourly(Base):
    __tablename__ = "subway_hourly"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    station_id: Mapped[int] = mapped_column(
        ForeignKey("subway_station.id"),
        nullable=False,
    )

    use_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    hour: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    passenger_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "station_id",
            "use_date",
            "hour",
            name="uq_station_date_hour",
        ),
    )


class WeatherProcessed(Base):
    __tablename__ = "weather_processed"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    date: Mapped[date] = mapped_column(
        Date,
        unique=True,
        nullable=False,
    )

    temp: Mapped[float | None] = mapped_column(
        Numeric(5, 2),
        nullable=True,
    )

    rainfall: Mapped[float | None] = mapped_column(
        Numeric(7, 2),
        nullable=True,
    )

    wind_speed: Mapped[float | None] = mapped_column(
        Numeric(5, 2),
        nullable=True,
    )

    humid: Mapped[float | None] = mapped_column(
        Numeric(5, 2),
        nullable=True,
    )

    snowfall: Mapped[float | None] = mapped_column(
        Numeric(7, 2),
        nullable=True,
    )

    year: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    month: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    day: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    quarter: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )


class SubwayStoreProcessed(Base):
    __tablename__ = "subway_store_processed"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    year: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    quarter: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    station_id: Mapped[int] = mapped_column(
        ForeignKey("subway_station.id"),
        nullable=False,
    )

    service_name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    mon_sales: Mapped[int] = mapped_column(Integer, nullable=False)
    tue_sales: Mapped[int] = mapped_column(Integer, nullable=False)
    wed_sales: Mapped[int] = mapped_column(Integer, nullable=False)
    thu_sales: Mapped[int] = mapped_column(Integer, nullable=False)
    fri_sales: Mapped[int] = mapped_column(Integer, nullable=False)
    sat_sales: Mapped[int] = mapped_column(Integer, nullable=False)
    sun_sales: Mapped[int] = mapped_column(Integer, nullable=False)

    sales_00_06: Mapped[int] = mapped_column(Integer, nullable=False)
    sales_06_11: Mapped[int] = mapped_column(Integer, nullable=False)
    sales_11_14: Mapped[int] = mapped_column(Integer, nullable=False)
    sales_14_17: Mapped[int] = mapped_column(Integer, nullable=False)
    sales_17_21: Mapped[int] = mapped_column(Integer, nullable=False)
    sales_21_24: Mapped[int] = mapped_column(Integer, nullable=False)

    weekday_sales: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    weekend_sales: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "year",
            "quarter",
            "station_id",
            "service_name",
            name="uq_store_year_quarter_station_service",
        ),
    )
class SubwayPopulationProcessed(Base):
    __tablename__ = "subway_population_processed"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    year: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    quarter: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    station_id: Mapped[int] = mapped_column(
        ForeignKey("subway_station.id"),
        nullable=False,
    )

    total_population: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    male_population: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    female_population: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    age_10: Mapped[int] = mapped_column(Integer, nullable=False)
    age_20: Mapped[int] = mapped_column(Integer, nullable=False)
    age_30: Mapped[int] = mapped_column(Integer, nullable=False)
    age_40: Mapped[int] = mapped_column(Integer, nullable=False)
    age_50: Mapped[int] = mapped_column(Integer, nullable=False)
    age_60_above: Mapped[int] = mapped_column(Integer, nullable=False)

    population_00_06: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    population_06_11: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    population_11_14: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    population_14_17: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    population_17_21: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    population_21_24: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    mon_population: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    tue_population: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    wed_population: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    thu_population: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    fri_population: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    sat_population: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    sun_population: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "year",
            "quarter",
            "station_id",
            name="uq_population_year_quarter_station",
        ),
    )

class Event(Base):
    __tablename__ = "event"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    station_id: Mapped[int] = mapped_column(
        ForeignKey("subway_station.id"),
        nullable=False,
    )

    event_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    district: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    end_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    event_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
    )

    __table_args__ = (
        UniqueConstraint(
            "station_id",
            "event_name",
            "start_date",
            name="uq_event_station_name_date",
        ),
    )

class SubwaySchoolProcessed(Base):
    __tablename__ = "subway_school_processed"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    station_id: Mapped[int] = mapped_column(
        ForeignKey("subway_station.id"),
        nullable=False,
        unique=True,
    )

    elementary_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    middle_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    high_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    university_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    total_school_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    __table_args__ = (
        UniqueConstraint(
            "station_id",
            name="uq_school_station",
        ),
    )