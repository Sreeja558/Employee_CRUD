from fastapi import FastAPI,HTTPException,Query
from pydantic import BaseModel,Field
from typing import List,Optional
from sqlalchemy import create_engine,Column,Integer,String,Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL="sqlite:///./database.db"

engine=create_engine(DATABASE_URL,connect_args={"check_same_thread":False})
SessionLocal=sessionmaker(bind=engine)
Base=declarative_base()

class Employee(Base):
    __tablename__="employees"
    id=Column(Integer,primary_key=True,index=True)
    name=Column(String,nullable=False)
    address=Column(String,nullable=False)
    salary=Column(Float,nullable=False)
    age=Column(Integer,nullable=False)

Base.metadata.create_all(bind=engine)

class EmployeeCreate(BaseModel):
    name:str=Field(...,min_length=2,pattern="^[A-Za-z ]+$")
    address:str
    salary:float=Field(...,gt=0)
    age:int=Field(...,gt=18)

class EmployeeUpdate(BaseModel):
    name:Optional[str]=Field(None,pattern="^[A-Za-z ]+$")
    address:Optional[str]
    salary:Optional[float]=Field(None,gt=0)
    age:Optional[int]=Field(None,gt=18)


class EmployeeResponse(BaseModel):
    id:int
    name:str
    address:str
    salary:float
    age:int

    class Config:
        from_attributes=True


app=FastAPI(title="Employee CRUD API")

@app.get("/")
def root():
    return {"message":"Employee CRUD API is running"}

@app.post("/employees",response_model=EmployeeResponse)
def create_employee(emp:EmployeeCreate):
    db=SessionLocal()
    employee=Employee(
        name=emp.name,
        address=emp.address,
        salary=emp.salary,
        age=emp.age
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    db.close()
    return employee

@app.get("/employees",response_model=List[EmployeeResponse])
def get_employees(skip:int=0,limit:int=10,search:Optional[str]=Query(None)):
    db=SessionLocal()
    query=db.query(Employee)
    if search:
        query=query.filter(Employee.name.contains(search))
    employees=query.offset(skip).limit(limit).all()
    db.close()
    return employees

@app.get("/employees/{emp_id}",response_model=EmployeeResponse)
def get_employee(emp_id:int):
    db=SessionLocal()
    employee=db.query(Employee).filter(Employee.id==emp_id).first()
    db.close()
    if not employee:
        raise HTTPException(status_code=404,detail="Employee not found")
    return employee

@app.put("/employees/{emp_id}",response_model=EmployeeResponse)
def update_employee(emp_id:int,emp:EmployeeUpdate):
    db=SessionLocal()
    employee=db.query(Employee).filter(Employee.id==emp_id).first()
    if not employee:
        db.close()
        raise HTTPException(status_code=404,detail="Employee not found")
    if emp.name is not None:
        employee.name=emp.name
    if emp.address is not None:
        employee.address=emp.address
    if emp.salary is not None:
        employee.salary=emp.salary
    if emp.age is not None:
        employee.age=emp.age
    db.commit()
    db.refresh(employee)
    db.close()
    return employee

@app.delete("/employees/{emp_id}")
def delete_employee(emp_id:int):
    db=SessionLocal()
    employee=db.query(Employee).filter(Employee.id==emp_id).first()
    if not employee:
        db.close()
        raise HTTPException(status_code=404,detail="Employee not found")
    db.delete(employee)
    db.commit()
    db.close()
    return {"message":"Employee deleted successfully"}
