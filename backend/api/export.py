from fastapi import APIRouter

router = APIRouter()

@router.post("/pdf")
def export_pdf():
    return {
        "message": "PDF endpoint working"
    }


@router.post("/pptx")
def export_ppt():
    return {
        "message": "PPT endpoint working"
    }