# Google-Facilitator-Program-Solutions

Browse 20 Google Cloud lab walkthroughs offline with Python 3.8 or newer.
The reader displays the notes as text. It never runs lab commands or connects
to Google Cloud. Review project IDs, regions, IAM roles and potential costs
before using any command from these historical examples.

![List lab walkthroughs, find a command and inspect nearby lines without executing the command.](docs/overview.svg)

## Find a lab

```sh
python3 labs.py list
python3 labs.py show 1
python3 labs.py show "Migrate a MySQL"
python3 labs.py search "gcloud container clusters create"
python3 labs.py search -C 2 "CREATE OR REPLACE TABLE"
```

`show` accepts a number from the current list or a unique title fragment.
The reader sorts the extensionless files in this folder by title, so numbers
may change when you add notes.

`search` matches literal text regardless of case. It marks hits with `>` and
shows line numbers plus one surrounding line on each side. Use `-C 0` for
matches alone. A search exits with status 0 for matches, 1 for no matches
and 2 for errors.

Run the offline tests with `python3 -B -m unittest -v`.
