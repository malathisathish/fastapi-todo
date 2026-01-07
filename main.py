from fastapi import FastAPI,Depends,HTTPException
from schemas import Todo as TodoSchema,TodoCreate
from sqlalchemy.orm import Session
from db import SessionLocal,engine
from models import Todo ,Base


app = FastAPI()


# CREATE TABLES AT STARTUP
Base.metadata.create_all(bind=engine)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#post - create a todo item
@app.post("/todos",response_model=TodoSchema)
def create(todo: TodoCreate,db: Session = Depends(get_db)):
    db_todo = Todo(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

#get - read all todo items
@app.get("/todos",response_model=list[TodoSchema])   
def read_todos(db: Session = Depends(get_db)):
    todos = db.query(Todo).all()
    return todos

#get single todo item by id
@app.get("/todos/{todo_id}",response_model=TodoSchema)
def read_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo

#put -update todo
@app.put("/todos/{todo_id}",response_model=TodoSchema)
def update_todo(todo_id:int, updated:TodoCreate, db:Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    for key,value in updated .dict().items():
        setattr(todo,key,value)
    db.commit()
    db.refresh(todo)
    return todo

#DELETE-delete todos
@app.delete("/todos/{todo_id}")
def delete_todo(todo_id:int,db:Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(todo)
    db.commit()
    return{"message": "todo deleted sucessfully"}
    