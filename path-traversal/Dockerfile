FROM python:3.11-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create public files and the flag
RUN mkdir -p /app/public && \
    echo "Welcome to the File Viewer! Browse our public documents." > /app/public/welcome.txt && \
    echo "This is a simple file viewing service for our team." > /app/public/about.txt && \
    echo "v1.0 - Initial release\nv1.1 - Added more documents" > /app/public/changelog.txt && \
    echo "FLAG{p4th_tr4v3rs4l_d0t_d0t_sl4sh}" > /app/flag.txt

COPY app.py .
EXPOSE 5000
CMD ["python", "app.py"]
