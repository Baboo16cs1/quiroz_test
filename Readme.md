# Project Setup Guide

## Local Environment Configuration

1. **Create the `.env` file**:
   - Copy the `.env-sample` file.
   - Rename it to `.env`.
2. **Set the variables**:
   - Populate the required environment variables in the `.env` file.
3. **Start the application**:
   - Run the following command:
     ```bash
     docker-compose up
     ```
4. **Access the application**:
   - Website: [http://127.0.0.1:8000/](http://127.0.0.1:8000/) 
   - PhpMyAdmin: [http://127.0.0.1:8080/](http://127.0.0.1:8080/)
   - NOTE: The above ports can be adjusted in .env to facilitate multiple projects at the same time.

## Git Workflow Commands

1. **Create a new branch**:
   ```bash
   git checkout -b branchname
   ```
2. **Stage changes**:
   ```bash
   git add .
   ```
3. **Commit changes**:
   ```bash
   git commit -m "commit message"
   ```
4. **Push changes to the remote repository**:
   ```bash
   git push origin branchname
   ```
5. **Update Head on Local**:
   ```bash
   git fetch --all
   ```

## Docker Related Commands
1. **Build container**
   ```bash
   docker compose up
   ```
   If it is required to build the container again to copy the source use the below command:
   ```bash
   docker compose up --build
   ```
2. **Enter Container Env**
   ```bash
   docker container exec -it container_id_here bash
   ```
3. **List Running Conatiners**
   ```bash
   docker container ls
   ```
4. **List All Containers**
   ```bash
   docker container ls -a
   ```

## Pip/Pipenv Related Commands
1. **Create venv on local**
   - Create folder .venv then run below commands
   ```bash
   pipenv shell
   ```
   ```bash
   pipenv install
   ```
2. **Generate requirements.txt(needed for our production workflow)**
   ```bash
   pip freeze > requirements.txt
   ```

## Django Related Commands
1. **Create app**
   - Create app folder inside front_main | admin | front_dashboard
   ```bash
   python manage.py startapp app_name directory_name/app_folder_name
   ```
2. **Collect Static Files**
   ```bash
   python manage.py collectstatic
   ```
3. **Make Migrations**
   ```bash
   python manage.py makemigrations
   ```
4. **Migrate**
   ```bash
   python manage.py migrate
   ```
5. **Generate Secret Key**
   ```
   python -c ‘import secrets; print(secrets.token_hex(100))’
   ```

## Toastr Notifications
1. **Success Message**
   toastr.success("Message", "Heading")

2. **Info Message**
   toastr.info("Message", "Heading")

3. **Warning Message**
   toastr.warning("Message", "Heading")

4. **Error Message**
   toastr.error("Message", "Heading")

5. **Configuration parameters script location**
   static\assets\common\js\toastr.min.js

## Default Loader in User Dashboard
1. Show pre-loader in dashboard templates use below method in script tags.
   ```bash
   showLoader();
   ```
2. To hide pre loader in dashboard templates use below method in script tags.
   ```bash
   hideLoader();
   ```

## Logger Configuration
1. Logs are generated in logs on root directory.
2. Deleting log file while container is up will result in error. In such cases restarting the container is required which will regenrate the required file automatically.

## Chat App
1. Copy keys from env-sample to env.
2. Un-comment pusher code in utils/context.py.
3. Un-comment pusher code in setting.py/context_processor.
4. Un-comment chat related url in coreapp/urls.py
5. To show chat in dashboard, un-comment Chat managment in sidebar (Client Dashboard).
6. Move footer script from private_chat.html to front_dashboard.html.
Note: Check updates-log.md v1.4.0 for file change references.

## References

### Django Jazzmin
- [Django Jazzmin Documentation](https://django-jazzmin.readthedocs.io/)

### User Dashboard
- [User Dashboard Static HTML](https://static.demoviewer4.com/dashboard/html/vertical-menu-template/)

### Django CKEditor
- [Django CKEditor 5 Package](https://pypi.org/project/django-ckeditor-5/)

### Toastr Notifications
- [Toastr Demo](https://codeseven.github.io/toastr/demo.html)