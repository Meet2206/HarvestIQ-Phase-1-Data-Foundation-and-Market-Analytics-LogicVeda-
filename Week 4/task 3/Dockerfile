FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python "Week 4/task 3/smoke_test.py"

CMD ["python", "Week 4/task 3/smoke_test.py"]
