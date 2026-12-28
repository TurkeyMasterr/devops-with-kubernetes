# RANDOM TODO: adds one todo, "Read <random Wikipedia article>", then exits
# Save as: the_project/todo_cronjob/random_todo.py
# It is not a server: no port, no loop. The CronJob decides when it runs.

import json
import os
import sys
import urllib.error
import urllib.request
from urllib.parse import urljoin

REQUIRED = ["RANDOM_URL", "TODO_BACKEND_URL"]
missing = [name for name in REQUIRED if not os.environ.get(name)]
if missing:
    sys.exit(f"Missing environment variables: {', '.join(missing)}")

RANDOM_URL = os.environ["RANDOM_URL"]
TODO_BACKEND_URL = os.environ["TODO_BACKEND_URL"]
MAX_LENGTH = 140  # todo-backend refuses anything longer
USER_AGENT = "random-todo-cronjob/2.9"  # Wikipedia may refuse requests without one


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Stops at the redirect, because we want its address and not the page."""

    def redirect_request(self, *args):
        return None


def random_article():
    """Asks for a random article and returns the address in the Location header."""
    request = urllib.request.Request(RANDOM_URL, headers={"User-Agent": USER_AGENT})
    try:
        urllib.request.build_opener(NoRedirect).open(request, timeout=10).close()
    except urllib.error.HTTPError as answer:
        # urllib reports an unfollowed redirect as an error, but it is what we want
        if answer.code in (301, 302, 303, 307, 308) and answer.headers["Location"]:
            return urljoin(RANDOM_URL, answer.headers["Location"])
        raise
    sys.exit(f"No redirect from {RANDOM_URL}")


def pick_todo():
    """Long titles can break the 140 character limit, so try a few articles."""
    for _ in range(5):
        todo = f"Read {random_article()}"
        if len(todo) <= MAX_LENGTH:
            return todo
        print(f"Too long, trying another: {todo}", flush=True)
    sys.exit("No article with a short enough address in 5 tries")


def send(todo):
    request = urllib.request.Request(
        TODO_BACKEND_URL,
        data=json.dumps({"text": todo}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    urllib.request.urlopen(request, timeout=10).close()


# A non-zero exit code is how Kubernetes learns that the Job failed
try:
    todo = pick_todo()
except OSError as error:
    sys.exit(f"Could not get an article from {RANDOM_URL}: {error}")
try:
    send(todo)
except OSError as error:
    sys.exit(f"Could not send the todo to {TODO_BACKEND_URL}: {error}")
print(f"Added: {todo}", flush=True)

