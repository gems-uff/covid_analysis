import os

BASE_DIR = os.path.dirname(os.path.realpath(__file__))
RESOURCES_DIR = BASE_DIR + os.sep + 'resources'
PROJECTS_FILE = RESOURCES_DIR + os.sep + 'projects.xlsx'
FILTERED_PROJECTS_FILE = RESOURCES_DIR + os.sep + 'filtered_projects.xlsx'

GITHUB_GRAPHQL_URL = 'https://api.github.com/graphql'
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')