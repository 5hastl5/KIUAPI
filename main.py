import requests
import xmltodict
from datetime import datetime, timedelta

class KiuAPI:
    def __init__(self, username, password):
        self.username = username.lower()
        self.password = password
        self.url = "https://idis.ieml.ru/Education/services/studentcard"
        self.namespace = "http://ieml.ru/ws/studentcard"

    def _send_soap_request(self, method_name, params_xml=""):
        headers = {
            "Content-type": 'text/xml;charset="utf-8"',
            "SOAPAction": f"{self.namespace}/{method_name}"
        }

        body = f"""<?xml version="1.0" encoding="UTF-8"?>
<SOAP-ENV:Envelope xmlns:SOAP-ENV="http://schemas.xmlsoap.org/soap/envelope/" xmlns:ns1="{self.namespace}" xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:ns2="{self.namespace}">
    <SOAP-ENV:Header>
        <ns2:UserCredentials>
            <xsd:string>{self.username}</xsd:string>
            <xsd:string>{self.password}</xsd:string>
        </ns2:UserCredentials>
    </SOAP-ENV:Header>
    <SOAP-ENV:Body>
        <ns1:{method_name}>
            <username>{self.username}</username>
            {params_xml}
        </ns1:{method_name}>
    </SOAP-ENV:Body>
</SOAP-ENV:Envelope>"""

        response = requests.post(self.url, headers=headers, data=body.encode('utf-8'))
        
        if response.status_code == 200:
            data_dict = xmltodict.parse(response.text)
            try:
                return data_dict['soap:Envelope']['soap:Body'][f'ns2:{method_name}Response']['return']
            except KeyError:
                return None
        return None

    def get_profile(self):
        return self._send_soap_request("getUserStatus")

    def get_marks(self):
        return self._send_soap_request("getMarks")
        
    def get_debts(self):
        return self._send_soap_request("getDebts")

    def get_exams(self):
        return self._send_soap_request("getExams")

    def get_schedule(self, days_forward=7):
        date_start = datetime.now().strftime("%d.%m.%Y")
        date_end = (datetime.now() + timedelta(days=days_forward)).strftime("%d.%m.%Y")
        params = f"<date1>{date_start}</date1><date2>{date_end}</date2>"
        return self._send_soap_request("getSchedule", params)

    def print_all_info(self):
        print("="*50)
        print(f"СБОР ДАННЫХ ДЛЯ: {self.username}")
        print("="*50)
        
        profile = self.get_profile()
        if profile:
            if profile.get('isstudent') == 'true':
                role_str = "Студент"
            elif profile.get('isteacher') == 'true':
                role_str = "Преподаватель"
            else:
                role_str = "Неизвестно"
                
            print("\n👤 ПРОФИЛЬ:")
            print(f"   ФИО: {profile.get('fio', profile.get('FIO', 'Не указано'))}")
            print(f"   Роль: {role_str}")
        
        marks = self.get_marks()
        if marks:
            print(f"\n🎓 ОЦЕНКИ (Всего: {len(marks) if isinstance(marks, list) else 1}):")
            if not isinstance(marks, list): 
                marks = [marks]
            
            for mark in marks[-5:]:
                print(f"   - {mark.get('discipline', '?')[:40]}... | {mark.get('activitytype', '?')} | Семестр: {mark.get('semester', '?')}")
        else:
            print("\n🎓 ОЦЕНКИ: Пусто")

        schedule = self.get_schedule(days_forward=7)
        if schedule:
            print("\n📅 РАСПИСАНИЕ (на 1 неделю):")
            if not isinstance(schedule, list): 
                schedule = [schedule]
            
            for lesson in schedule:
                date_str = lesson.get('dateDescription', '')
                time_str = lesson.get('time', '')
                subj = lesson.get('discipline', '')
                room = lesson.get('auditoriums_string', '')
                teacher = lesson.get('teachers_string', '')
                type_lesson = lesson.get('studytype', '')
                
                print(f"   [{date_str}] ⏰ {time_str}")
                print(f"   Предмет: {subj} ({type_lesson})")
                print(f"   Кабинет: {room}")
                print(f"   Препод:  {teacher}")
                print("   ---")
        else:
            print("\n📅 РАСПИСАНИЕ: Пусто")

if __name__ == "__main__":
    LOGIN = "логин"
    PASSWORD = "telegram_код"
    
    api = KiuAPI(LOGIN, PASSWORD)
    api.print_all_info()