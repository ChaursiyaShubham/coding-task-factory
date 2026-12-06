from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class ValidationMetrics(BaseModel):
    base_regression_passed: bool = Field(..., description="पुराने टेस्ट बेस वर्जन पर पास हुए या नहीं")
    feature_test_failed_before_patch: bool = Field(..., description="नया टेस्ट समाधान से पहले फेल हुआ या नहीं (Fail-to-Pass)")
    feature_test_passed_after_patch: bool = Field(..., description="नया टेस्ट समाधान के बाद पास हुआ या नहीं")
    regression_passed_after_patch: bool = Field(..., description="पुराने टेस्ट समाधान के बाद भी पास रहे या नहीं")
    is_valid_task: bool = Field(..., description="क्या यह टास्क सभी मानकों पर खरा उतरा")
    execution_logs: Dict[str, str] = Field(default_factory=dict)

class GeneratedTaskDraft(BaseModel):
    task_id: str
    title: str
    problem_statement: str = Field(..., description="AI कोडिंग एजेंट के लिए स्पष्ट फीचर रिक्वायरमेंट")
    target_file: str = Field(..., description="जिस फाइल में बदलाव करना है")
    updated_target_code: str = Field(..., description="नए फीचर के साथ उस फाइल का पूरा अपडेटेड कोड")
    new_test_file: str = Field(..., description="नए फीचर को जांचने वाली टेस्ट फाइल का पाथ")
    new_test_code: str = Field(..., description="pytest टेस्ट केस का पूरा कोड")

class TaskPackage(BaseModel):
    task_id: str
    repository_url: str
    base_commit: str
    language: str = "Python"
    framework: str = "pytest"
    title: str
    problem_statement: str
    reference_patch: str
    test_patch: str
    validation_evidence: ValidationMetrics
