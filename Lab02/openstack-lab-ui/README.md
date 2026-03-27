# OpenStack Lab UI

Flask app + frontend dashboard de demo cac thao tac OpenStack API cho lab Distributed Computing Systems.

## Yeu cau
- Python 3.10+
- Tai khoan OpenStack hop le
- Cac endpoint OpenStack:
  - Identity
  - Compute
  - Network
  - Image
  - Load Balancer

## Chay local
1. Mo terminal trong thu muc project:
   `cd C:\Users\Admin\Desktop\DISTRIBUTED-COMPUTING-SYSTEMS\Lab02\openstack-lab-ui`
2. Tao virtual environment:
   `python -m venv .venv`
3. Kich hoat virtual environment:
   PowerShell: `.\.venv\Scripts\Activate.ps1`
4. Cai dependencies:
   `pip install -r requirements.txt`
5. Tao file cau hinh tu mau:
   `Copy-Item .env.example .env`
6. Dien cac gia tri trong `.env`:
   - `OS_USERNAME`
   - `OS_PASSWORD`
   - `OS_PROJECT_NAME`
   - cac URL OpenStack neu can
7. Chay ung dung:
   `python app.py`
8. Mo trinh duyet:
   `http://127.0.0.1:5000`

## Cac chuc nang chinh
- Authentication
- Key pair management
- Network / subnet management
- Router management
- Security group management
- Instance management
- Floating IP management
- Load balancer management
- Scale up / scale down instance vao pool

## Luu y
- Khong commit file `.env` hoac private key `.pem`.
- Neu cloud yeu cau flavor zero-disk, hay chon `Create New Volume = Yes` khi tao instance.
- Neu VM bi loi DNS luc boot, user-data nen set nameserver truoc khi `apt update`.
