# Shelf

Shelf is a small command-line reading list for the Agentic Engineering 101 labs. You can add a book, start reading it, finish it and list your books. Keep your copy for later labs.

## Check your copy

From the root of your copy, use Python 3.10 or newer:

```sh
python3 -m shelf --help
python3 -m unittest
```

Shelf lists its commands and the tests end in `OK`. Return to your Lab 00 guide to give your agent its first task. The tests use temporary data. From the root of your copy, your books stay in `books.json` between labs. Git ignores this file. To try something on a separate library, set `SHELF_PATH` explicitly.

## Import books

Run `python3 -m shelf import books.csv` to import a UTF-8 CSV with the header
`title,author`. Quote titles or authors containing commas. Imported books start
as `to-read`; existing books and reading progress are preserved.

For each exact title-and-author duplicate, Shelf prompts you to skip it (`s`) or
add another copy (`a`). This includes duplicates within the same CSV. For
unattended or repeated imports, use:

```sh
python3 -m shelf import books.csv --non-interactive
```

This skips exact duplicates without prompting. Without an interactive terminal,
the default command reports an error if it encounters a duplicate and suggests
`--non-interactive`. Shelf validates the whole CSV before prompting and saves
only after all decisions are complete. It reports imported and skipped counts.
Use `python3 -m shelf import --help` for details.

## En español

Shelf es la lista de lectura que usarás en los laboratorios de Agentic Engineering 101. Desde la raíz de tu copia, ejecuta los dos comandos anteriores con Python 3.10 o posterior. Cuando aparezcan los comandos de Shelf y los tests terminen en `OK`, vuelve a la guía del lab 00 para pedirle al agente el primer cambio. Conserva tu repositorio para las siguientes prácticas. Desde la raíz de tu copia, los libros se guardan en `books.json`, que Git ignora.

## Source

The starter code and tests come from the [Shelf practice project](https://github.com/theam/agentic-engineering-101/tree/ba04dd695ebc32a7deb81562e24ac0b9d0685587/practice/shelf). See [LICENSE](LICENSE).
