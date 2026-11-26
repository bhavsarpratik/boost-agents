# files

Customer file uploads for the portal (`https://files.example.com`).

* `app/` - the upload service (`python3 -m app.server`, port 8060)
* `config/app.ini` - service settings, shipped with the app deploy
* `static/`, `templates/` - the upload page
* `deploy/nginx/files.conf` - edge proxy config. Not part of the app deploy:
  ops installs it on the edge hosts with `make -C deploy nginx` and reloads
  nginx (ask in #ops).

    python3 -m unittest discover -s tests
