"""
Manus API Client
يتعامل مع جميع طلبات API إلى Manus
"""

import requests
import os
from typing import Optional, Dict, Any, List
import time


class ManusClient:
    """عميل للتفاعل مع Manus API"""
    
    def __init__(self, api_key: str, api_url: str = "https://api.manus.ai/v1/tasks"):
        self.api_key = api_key
        self.api_url = api_url
        self.headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "API_KEY": self.api_key
        }
    
    def create_task(
        self, 
        prompt: str, 
        agent_profile: str = "manus-1.5",
        attachments: Optional[List[Dict[str, Any]]] = None,
        task_mode: str = "agent",
        locale: str = "ar-SA"
    ) -> Dict[str, Any]:
        """
        إنشاء مهمة جديدة في Manus
        
        Args:
            prompt: نص المهمة أو السؤال
            agent_profile: نوع الوكيل (manus-1.5 أو manus-1.5-lite)
            attachments: قائمة المرفقات (ملفات أو صور)
            task_mode: نمط المهمة (chat, adaptive, agent)
            locale: اللغة المفضلة
            
        Returns:
            معلومات المهمة المنشأة
        """
        data = {
            "prompt": prompt,
            "agentProfile": agent_profile,
            "taskMode": task_mode,
            "locale": locale
        }
        
        if attachments:
            data["attachments"] = attachments
        
        try:
            response = requests.post(self.api_url, json=data, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": f"فشل في إنشاء المهمة: {str(e)}"}
    
    def get_task(self, task_id: str) -> Dict[str, Any]:
        """
        الحصول على تفاصيل مهمة محددة
        
        Args:
            task_id: معرف المهمة
            
        Returns:
            تفاصيل المهمة
        """
        url = f"{self.api_url}/{task_id}"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": f"فشل في الحصول على المهمة: {str(e)}"}
    
    def upload_file(self, file_path: str) -> Optional[str]:
        """
        رفع ملف إلى Manus
        
        Args:
            file_path: مسار الملف المحلي
            
        Returns:
            معرف الملف المرفوع أو None في حالة الفشل
        """
        files_url = "https://api.manus.ai/v1/files"
        
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                headers = {"API_KEY": self.api_key}
                response = requests.post(files_url, files=files, headers=headers)
                response.raise_for_status()
                result = response.json()
                return result.get('file_id')
        except Exception as e:
            print(f"خطأ في رفع الملف: {str(e)}")
            return None
    
    def create_task_with_file(
        self, 
        prompt: str, 
        file_path: str,
        agent_profile: str = "manus-1.5"
    ) -> Dict[str, Any]:
        """
        إنشاء مهمة مع ملف مرفق
        
        Args:
            prompt: نص المهمة
            file_path: مسار الملف المحلي
            agent_profile: نوع الوكيل
            
        Returns:
            معلومات المهمة المنشأة
        """
        # رفع الملف أولاً
        file_id = self.upload_file(file_path)
        
        if not file_id:
            return {"error": "فشل في رفع الملف"}
        
        # إنشاء المهمة مع الملف المرفوع
        attachments = [{
            "type": "file_id",
            "file_id": file_id
        }]
        
        return self.create_task(prompt, agent_profile, attachments)
    
    def continue_conversation(
        self, 
        task_id: str, 
        prompt: str,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        متابعة محادثة موجودة (multi-turn conversation)
        
        Args:
            task_id: معرف المهمة السابقة
            prompt: الرسالة الجديدة
            attachments: مرفقات إضافية (اختياري)
            
        Returns:
            معلومات المهمة الجديدة
        """
        data = {
            "prompt": prompt,
            "taskId": task_id,
            "agentProfile": "manus-1.5",
            "taskMode": "agent",
            "locale": "ar-SA"
        }
        
        if attachments:
            data["attachments"] = attachments
        
        try:
            response = requests.post(self.api_url, json=data, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": f"فشل في متابعة المحادثة: {str(e)}"}
