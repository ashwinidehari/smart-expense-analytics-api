#User signup+JWT Login+Secure Profile Route
from fastapi import FastAPI, Depends,HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel, EmailStr
from typing import Optional
import os
from groq import Groq

import models
import auth
from database import engine, get_db

client=Groq(api_key=os.getenv("GROQ_API_KEY"))

models.Base.metadata.create_all(bind=engine)

app= FastAPI(title="Smart Expense & Analytics API")

#pydantic Schemas
class UserCreate(BaseModel):
    name:str
    email:EmailStr
    password:str

class ExpenseCreate(BaseModel):
    title:str
    amount:float
    category:str


@app.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(user:UserCreate, db:Session=Depends(get_db)):
    existing_user=db.query(models.User).filter(models.User.email==user.email).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    new_user=models.User(
        name=user.name,
        email=user.email,
        hashed_password=auth.hash_password(user.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message":"User created successfully", "user_id":new_user.id, "email":new_user.email}

@app.post("/login")
def login(form_data:OAuth2PasswordRequestForm=Depends(), db:Session=Depends(get_db)):
    user = db.query(models.User).filter(models.User.email==form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    access_token=auth.create_access_token(data={"sub":user.email})
    return {"access_token":access_token, "token_type":"bearer"}

@app.get("/me")
def get_my_profile(current_user:models.User=Depends(auth.get_current_user)):
    return {
        "id":current_user.id,
        "name":current_user.name,
        "email":current_user.email
    }
@app.post("/expenses", status_code=status.HTTP_201_CREATED)
def add_expense(
    expense:ExpenseCreate,
    db:Session=Depends(get_db),
    current_user:models.User=Depends(auth.get_current_user)   
):
    if expense.amount<=0:
        raise HTTPException(status_code=400, detail="Amount must be greater than 0")
    
    new_expense=models.Expense(
        title=expense.title,
        amount=expense.amount,
        category=expense.category.capitalize(),
        user_id=current_user.id
    )
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return new_expense

@app.get("/expenses")
def get_expenses(
    category:Optional[str]=None,
    skip:int=0,
    limit:int=10,
    db:Session=Depends(get_db),
    current_user:models.User=Depends(auth.get_current_user)
):
    query=db.query(models.Expense).filter(models.Expense.user_id==current_user.id)
    if category:
        query=query.filter(models.Expense.category==category.capitalize())

    expenses=query.offset(skip).limit(limit).all()
    return {"count":len(expenses), "expenses":expenses}

@app.get("/expenses/summary")
def get_expense_summary(
    db:Session=Depends(get_db),
    current_user:models.User=Depends(auth.get_current_user)
):
    total_spent=db.query(func.sum(models.Expense.amount)).filter(models.Expense.user_id==current_user.id).scalar() or 0.0

    category_breakdown=db.query(
        models.Expense.category,
        func.sum(models.Expense.amount).label("total")
    ).filter(
        models.Expense.user_id==current_user.id
    ).group_by(models.Expense.category).all()

    return {
        "user":current_user.name,
        "total_spent":total_spent,
        "by_category":{cat:amt for cat, amt in category_breakdown}
    }

@app.delete("/expenses/{expense_id}")
def delete_expense(
    expense_id:int,
    db:Session=Depends(get_db),
    current_user:models.User=Depends(auth.get_current_user)
):
    expense=db.query(models.Expense).filter(
        models.Expense.id==expense_id,
        models.Expense.user_id==current_user.id
    ).first()

    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found or not authorized")

    db.delete(expense)
    db.commit()
    return {"message":"Expense deleted successfully"}

@app.get("/expenses/ai-insights")
def get_ai_saving_insights(
    db: Session=Depends(get_db),
    current_user: models.User=Depends(auth.get_current_user)
):
    category_breakdown= db.query(
        models.Expense.category,
        func.sum(models.Expense.amount).label("total")
    ).filter(
        models.Expense.user_id==current_user.id
    ).group_by(models.Expense.category).all()

    if not category_breakdown:
        return {"message": "Add some expenses first to get AI saving tips!"}
    summary_text=",".join([f"{cat}: ₹{amt}" for cat, amt in category_breakdown])
    prompt=f"User {current_user.name} has these expenses:{summary_text}. Give 3 short, practical money-saving tips in bullet points."

    models_list=client.models.list().data
    active_model=[m.id for m in models_list if "whisper" not in m.id and "guard" not in m.id][-1]

    chat_completion= client.chat.completions.create(
        messages=[{"role":"user", "content":prompt}],
        model=active_model,
    )

    return {
        "user": current_user.name,
        "spending_summary": summary_text,
        "ai_saving_tips": chat_completion.choices[0].message.content
    }