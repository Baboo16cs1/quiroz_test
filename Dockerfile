# Use the Python 3.12-slim image (Debian-based)
FROM python:3.12-slim

ARG PROJECT_NAME
# Set the working directory using the argument
WORKDIR /${PROJECT_NAME}

# Install system dependencies for MariaDB and SSL
RUN apt-get update && apt-get install -y \
    gcc \
    libmariadb-dev \     
    default-libmysqlclient-dev \  
    pkg-config \
    ca-certificates \      
    && rm -rf /var/lib/apt/lists/*  

# Install pipenv
RUN pip3 install pipenv

# Copy Pipfile and Pipfile.lock
COPY Pipfile Pipfile
COPY Pipfile.lock Pipfile.lock

# Install Python dependencies
RUN pipenv install --system --deploy

# Copy the rest of the application code
COPY . .