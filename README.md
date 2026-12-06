# Cyber Security Base 2025 Project I

This project demonstrates a web site with five security flaws.

## How to use

### Preparations

1. Make sure that `Python version 3.14` has been installed on your computer.
2. Make sure that `Poetry version 2.3.2` has been installed on your computer.
3. Download the project or clone the repository to your computer.

### Installation

1. Inside the directory `cybersecproject` install dependencies by running the command:

```bash
poetry install
```

2. Create .env file:

```bash
potery run python3 src/manage.py create_env
```

3. Create the database:

```bash
potery run python3 src/manage.py migrate
```

### Start the web site

1. Start the server:

```bash
poetry run python3 src/manage.py runserver
```

2. Open the site in a browser by using URL  `http://localhost:8000`. You must use `localhost` instead of the internal IP address for the site to work as intended.

The database already contains three users:
| username | password | superuser |
| :----:|:-----| :---------|
| admin | thesuperboss | Yes |
| onerva | letsplayhayday | No |
| seppo | smithingismylife | No |
