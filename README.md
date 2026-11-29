# Blog API - Homework 2, 3, 4

This is my Django Blog API project.

## Technologies

Python, Django, Django REST Framework, Django Unfold,
SQLite, Faker, JWT, Redis and Celery.

## How to run

Install requirements:

```bash
pip install -r requirements/base.txt
```

Configure BLOG_ENV_ID, BLOG_SECRET_KEY, BLOG_DEBUG
and BLOG_REDIS_URL in the .env file.

```bash
python manage.py migrate
python manage.py seed
```

Start Redis:

```bash
redis-server
redis-cli ping
```

Start Django:

```bash
python manage.py runserver
```

Start Celery:

```bash
celery -A settings worker --loglevel=info
```

For Windows:

```bash
celery -A settings worker --loglevel=info --pool=solo
```

## Homework 3

I created 50 ORM queries for users, posts,
comments, categories and tags.

```bash
python manage.py queries
python manage.py queries --number 31
python manage.py queries --number 31 --sql
```

Queries 40-44 change database data.

## Homework 4

I added REST API, JWT authentication, Redis caching
and Celery email notifications.

Base URL: http://127.0.0.1:8000

## API endpoints

| Method | Endpoint | Access |
| --- | --- | --- |
| POST | /api/auths/v1/users/register | Public |
| POST | /api/auths/v1/users/login | Public |
| POST | /api/auths/v1/token/refresh | Public |
| GET | /api/auths/v1/users/me | Authenticated |
| PATCH | /api/auths/v1/users/me | Authenticated |
| GET | /api/blog/v1/categories | Public |
| GET | /api/blog/v1/tags | Public |
| GET | /api/blog/v1/posts | Public |
| GET | /api/blog/v1/posts/{id} | Public for published posts |
| POST | /api/blog/v1/posts | Authenticated |
| PATCH | /api/blog/v1/posts/{id} | Author |
| DELETE | /api/blog/v1/posts/{id} | Author or staff, subject to visibility |
| GET | /api/blog/v1/posts/{id}/comments | Public |
| POST | /api/blog/v1/posts/{id}/comments | Authenticated |

## JWT

Register and log in.
Copy X-Access-Token from the response headers.
Select Bearer Token in Postman and paste the token.

Access token: 15 minutes.
Refresh token: 1 day.

To refresh the token, send a POST request to
/api/auths/v1/token/refresh.

```json
{
    "refresh": "YOUR_REFRESH_TOKEN"
}
```

The new access token is returned in X-Access-Token.

## Pagination and filtering
10 posts per page.
Examples:
/api/blog/v1/posts?page=2
/api/blog/v1/posts?category=django

## Redis
Categories and tags are cached for 10 minutes.
Redis URL is configured using BLOG_REDIS_URL.

## Celery
Celery sends an email notification to the post author
when another user adds a comment.
The email is displayed in the console.

## Postman
I used Postman to test the API.
Collection: docs/blog-api.postman_collection.json