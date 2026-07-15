import json
from typing import Dict, List, Optional
from openai import OpenAI
from app.core.config import settings
from app.schemas.appointment import SymptomCreate

client = OpenAI(api_key=settings.OPENAI_API_KEY)

class LLMService:
    @staticmethod
    def generate_pre_visit_summary(symptoms: List[SymptomCreate]) -> Dict[str, str]:
        """
        Generate AI summary from patient symptoms
        Returns: {
            "urgency_level": "Low|Medium|High",
            "chief_complaint": str,
            "suggested_questions": str (JSON array)
        }
        """
        if not settings.OPENAI_API_KEY:
            return {
                "urgency_level": "Medium",
                "chief_complaint": "Manual review required",
                "suggested_questions": json.dumps([
                    "Can you describe your symptoms in detail?",
                    "When did you first notice these symptoms?",
                    "Have you taken any medications for this?"
                ])
            }
        
        try:
            # Format symptoms for the prompt
            symptoms_text = "\n".join([
                f"- {s.symptom_name}: {s.description or 'No description'} "
                f"(Duration: {s.duration or 'Not specified'}, Severity: {s.severity or 'Not specified'})"
                for s in symptoms
            ])
            
            prompt = f"""Analyse these symptoms and return: urgency level (Low / Medium / High), chief complaint, and three suggested questions for the doctor. Symptoms:
{symptoms_text}

Return the response in the following JSON format:
{{
    "urgency_level": "Low|Medium|High",
    "chief_complaint": "Brief summary of main issue",
    "suggested_questions": ["Question 1", "Question 2", "Question 3"]
}}"""
            
            response = client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a medical assistant helping to analyze patient symptoms. Always return valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            return {
                "urgency_level": result.get("urgency_level", "Medium"),
                "chief_complaint": result.get("chief_complaint", "Multiple symptoms reported"),
                "suggested_questions": json.dumps(result.get("suggested_questions", []))
            }
            
        except Exception as e:
            print(f"LLM Error in pre-visit summary: {str(e)}")
            # Graceful fallback
            return {
                "urgency_level": "Medium",
                "chief_complaint": symptoms[0].symptom_name if symptoms else "Consultation needed",
                "suggested_questions": json.dumps([
                    "Can you describe your symptoms in detail?",
                    "When did you first notice these symptoms?",
                    "Have you taken any medications for this?"
                ])
            }
    
    @staticmethod
    def generate_post_visit_summary(
        diagnosis: str,
        clinical_notes: str,
        prescriptions: List[Dict]
    ) -> str:
        """
        Convert clinical notes into patient-friendly summary
        """
        if not settings.OPENAI_API_KEY:
            return f"Diagnosis: {diagnosis}\n\nFollow the prescribed medications and schedule provided by your doctor."
        
        try:
            # Format prescriptions
            prescription_text = "\n".join([
                f"- {p['medication_name']}: {p['dosage']}, {p['frequency']} for {p['duration']}"
                + (f" ({p['instructions']})" if p.get('instructions') else "")
                for p in prescriptions
            ])
            
            prompt = f"""Convert these clinical notes into a patient-friendly summary with medication schedule and follow-up steps:

Diagnosis: {diagnosis}

Clinical Notes: {clinical_notes}

Prescriptions:
{prescription_text}

Create a clear, easy-to-understand summary for the patient including:
1. What the diagnosis means in simple terms
2. Medication schedule with clear instructions
3. Follow-up steps and precautions
4. When to seek immediate medical attention if needed"""
            
            response = client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a medical assistant helping to explain clinical information to patients in simple, clear language."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"LLM Error in post-visit summary: {str(e)}")
            # Graceful fallback
            fallback = f"""**Your Diagnosis:** {diagnosis}

**Prescribed Medications:**
"""
            for p in prescriptions:
                fallback += f"\n• {p['medication_name']}: Take {p['dosage']}, {p['frequency']} for {p['duration']}"
                if p.get('instructions'):
                    fallback += f"\n  Instructions: {p['instructions']}"
            
            fallback += f"\n\n**Doctor's Notes:** {clinical_notes}\n\n**Important:** Follow your medication schedule and contact your doctor if symptoms worsen."
            
            return fallback
