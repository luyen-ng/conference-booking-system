FROM python:3.9-slim

# create app directory
WORKDIR /app

# copy requirements file and install dependencies into container
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy project files into container
COPY . .

# open port 80 for the app
EXPOSE 80

# command to run the app at port 80
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80"]