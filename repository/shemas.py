from pydantic import BaseModel, field_validator, model_validator, computed_field, Field, field_serializer


class MovieData(BaseModel):
    id: int | None = None
    title_ru: str = Field(..., min_length=2, description="Film's name")
    title_en: str
    year: int = Field(gt=1900, lt=2027)
    director: str
    country: str
    genre: str
    duration_min: int
    rating_kinopoisk: float
    imdb_rating: float

    @property
    def is_new(self):
        if self.year >= 2025:
            return True
        else:
            return False

    @field_validator("genre")
    @classmethod
    def genre_to_lower(cls, value: str):
        return value.lower()

    # @field_serializer("rating_kinopoisk", "imdb_rating")
    # def serialize_ratings(self, value: float):
    #     return str(value).replace(".", ",")

    @field_validator("rating_kinopoisk", "imdb_rating", mode="before")
    @classmethod
    def parse_ratings(cls, value: float):
        return float(str(value).replace(",", "."))

    # @computed_field
    @property
    def avg_rating(self) -> float:
        return (self.rating_kinopoisk + self.imdb_rating) / 2


class MoviesDBInfo(BaseModel):
    database_name: str
    total_records: int = Field(..., ge=0)
    movies: list[MovieData] = Field(default_factory=list)

    @model_validator(mode="after")
    def count_films(self):
        if self.total_records != len(self.movies):
            raise ValueError("БД повреждена, заявленное количество фильмов не соответствует фактическому")
        return self