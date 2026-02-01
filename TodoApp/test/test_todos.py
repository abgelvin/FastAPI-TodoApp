from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from ..database import Base
from ..main import app
from ..routers.todos import get_db, get_current_user
from fastapi.testclient import TestClient
from fastapi import status
import pytest
from ..models import Todos
from .utils import *


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


# Tests get all todos 
def test_read_all_authenticated(test_todo):
    response = client.get("/todos")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [{'id': 1,
                                'title': 'Learn to code',
                                'description': 'Need to learn every day',
                                'priority': 5,
                                'complete': False,
                                'owner_id': 1}]


# Tests get one todo by id
def test_read_one_authenticated(test_todo):
    response = client.get("todos/todo/1")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {'id': 1,
                                'title': 'Learn to code',
                                'description': 'Need to learn every day',
                                'priority': 5,
                                'complete': False,
                                'owner_id': 1}


# Tests get one todo by id not found
def test_read_one_authenticated_not_found():
    response = client.get("/todos/todo/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {'detail': 'Todo Not Found'}


# Tests create a todo
def test_create_todo(test_todo):
    request_data = {
        'title': 'New todo',
        'description': 'New todo description',
        'priority': 5,
         'complete': False,
    }

    response = client.post('/todos/todo/', json=request_data)
    assert response.status_code == status.HTTP_201_CREATED

    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 2).first()
    assert model.title == request_data.get('title')
    assert model.description == request_data.get('description')
    assert model.priority == request_data.get('priority')
    assert model.complete == request_data.get('complete')


# Tests update a todo by id
def test_update_todo(test_todo):
    request_data = {
        'title': 'Change the title of the todo already saved',
        'description': 'Need to learn everyday!',
        'priority': 5,
        'complete': False,
    }

    response = client.put('/todos/todo/1', json=request_data)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 1).first()
    assert model.title == 'Change the title of the todo already saved'


# Tests update a todo by id not found
def test_update_todo_not_found(test_todo):
    request_data = {
        'title': 'Change the title of the todo already saved',
        'description': 'Need to learn everyday!',
        'priority': 5,
        'complete': False,
    }

    response = client.put('/todos/todo/999', json=request_data)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {'detail': 'Todo Not Found'}


# Tests delete a todo by id
def test_delete_todo(test_todo):
    response = client.delete('/todos/todo/1')
    assert response.status_code == status.HTTP_204_NO_CONTENT
    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 1).first()
    assert model is None


# Tests delete a todo by id not found
def test_delete_todo_not_found():
    response = client.delete('/todos/todo/999')
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {'detail': 'Todo not found.'}






