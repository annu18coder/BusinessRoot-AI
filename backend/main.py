from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from uuid import uuid4
import pandas as pd
from io import BytesIO
from algorithms.habir_engine import run_habir_engine

from services.data_profiler import profile_dataframe
from agents.workflow import business_workflow


app = FastAPI(
    title="BusinessRoot AI",
    description="Autonomous Business Investigation System",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://business-root-ai.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Temporary storage for uploaded datasets
DATASETS = {}
MAX_STORED_DATASETS = 10


@app.get("/")
def home():
    return {
        "message": "Welcome to BusinessRoot AI"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "BusinessRoot AI",
        "backend": "running"
    }


@app.post("/profile-csv")
async def profile_csv(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file."
        )

    content = await file.read()

    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="File size must be below 5 MB."
        )

    try:
        df = pd.read_csv(BytesIO(content))

        if df.empty:
            raise HTTPException(
                status_code=400,
                detail="The CSV file is empty."
            )

        # Generate a unique ID for this dataset
        dataset_id = str(uuid4())

        # Store the actual DataFrame
        DATASETS[dataset_id] = df.copy()

        # Limit temporary storage
        while len(DATASETS) > MAX_STORED_DATASETS:
            oldest_id = next(iter(DATASETS))
            del DATASETS[oldest_id]

        profile = profile_dataframe(df)

        preview_df = df.head(10).astype(object)
        preview_df = preview_df.where(pd.notna(preview_df), None)

        return {
            **profile,
            "dataset_id": dataset_id,
            "preview_columns": list(df.columns),
            "preview_rows": preview_df.to_dict(orient="records"),
            "preview_total_rows": len(df)
        }

    except pd.errors.EmptyDataError:
        raise HTTPException(
            status_code=400,
            detail="The CSV contains no readable data."
        )

    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Unable to decode this CSV file."
        )

    except HTTPException:
        raise

    except Exception as exc:
        print("CSV PROCESSING ERROR:", repr(exc))
        raise HTTPException(
            status_code=400,
            detail="Unable to process this CSV file."
        )


class AnalysisRequest(BaseModel):
    question: str
    dataset_id: Optional[str] = None
    profile: Optional[dict] = None


@app.post("/analyze")
def analyze_business(request: AnalysisRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter a business question."
        )

    try:
        # Retrieve the original DataFrame if dataset_id is provided
        if request.dataset_id:
            df = DATASETS.get(request.dataset_id)

            if df is None:
                raise HTTPException(
                    status_code=404,
                    detail="Dataset not found. Please upload the CSV again."
                )

            profile = profile_dataframe(df)

        else:
            # Backward compatibility with the existing frontend
            if not request.profile:
                raise HTTPException(
                    status_code=400,
                    detail="Please upload a dataset before analysis."
                )

            profile = request.profile

        # Existing LangGraph workflow remains unchanged
        workflow_result = business_workflow.invoke({
            "profile": profile,
            "question": request.question,
            "analysis": {}
        })

        analysis_result = workflow_result.get("analysis", {})
        validation_result = workflow_result.get("validation", {})
        visualization_result = workflow_result.get("visualization", {})
        if request.dataset_id:
            habir_result = run_habir_engine(df, request.question)
        else:
            habir_result = {
                "agent": "HABIR Engine",
                "status": "skipped",
                "message": "HABIR requires the original uploaded DataFrame."
            }
        
        return {
            "status": "success",
            "question": request.question,
            "analysis": analysis_result,
            "visualization": visualization_result,
            "validation": validation_result,
            "habir": habir_result
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("BUSINESS ANALYSIS ERROR:", repr(exc))

        raise HTTPException(
            status_code=502,
            detail="Business analysis failed. Check backend terminal."
        )
