"""Command-line interface for the Password Generator & Manager."""

import argparse
import getpass
import sys

from .generator import generate_password, generate_word_password
from .vault import Vault, VaultError


def _ask_master_password(prompt="Enter master password: "):
    return getpass.getpass(prompt)


def _ask_password(prompt="Enter password (leave blank to generate one): "):
    return getpass.getpass(prompt)


def cmd_generate(args):
    try:
        if args.mode == "words":
            password = generate_word_password(
                words=args.words,
                separator=args.separator,
                min_syllables=args.min_syllables,
                max_syllables=args.max_syllables,
                include_digits=not args.no_digits,
                include_symbols=not args.no_symbols,
                capitalize=args.capitalize,
            )
        else:
            password = generate_password(
                length=args.length,
                use_lower=not args.no_lower,
                use_upper=not args.no_upper,
                use_digits=not args.no_digits,
                use_symbols=not args.no_symbols,
                exclude_ambiguous=args.exclude_ambiguous,
            )
    except ValueError as exc:
        print("Error: {}".format(exc), file=sys.stderr)
        return 1
    print(password)
    return 0


def cmd_save(args):
    vault = Vault(args.vault)
    master = _ask_master_password("Create/enter master password for vault: ")

    password = args.password
    if not password:
        if args.mode == "words":
            generated = generate_word_password(
                words=args.words,
                separator=args.separator,
                min_syllables=args.min_syllables,
                max_syllables=args.max_syllables,
                include_digits=not args.no_digits,
                include_symbols=not args.no_symbols,
                capitalize=args.capitalize,
            )
        else:
            generated = generate_password(
                length=args.length,
                use_lower=not args.no_lower,
                use_upper=not args.no_upper,
                use_digits=not args.no_digits,
                use_symbols=not args.no_symbols,
            )
        print("Generated password: {}".format(generated))
        use_generated = input("Use this generated password? (y/N): ").strip().lower()
        password = generated if use_generated == "y" else _ask_password("Enter password: ")

    if not password:
        print("Error: no password provided.", file=sys.stderr)
        return 1

    try:
        vault.add_entry(master, args.service, args.user or "", password)
    except VaultError as exc:
        print("Error: {}".format(exc), file=sys.stderr)
        return 1
    print("Saved entry for '{}'.".format(args.service))
    return 0


def cmd_get(args):
    vault = Vault(args.vault)
    master = _ask_master_password("Enter master password: ")
    try:
        entry = vault.get_entry(master, args.service)
    except VaultError as exc:
        print("Error: {}".format(exc), file=sys.stderr)
        return 1
    if entry is None:
        print("No entry found for '{}'.".format(args.service), file=sys.stderr)
        return 1
    print("Service : {}".format(args.service))
    print("Username: {}".format(entry.get("username", "")))
    print("Password: {}".format(entry.get("password", "")))
    return 0


def cmd_list(args):
    vault = Vault(args.vault)
    master = _ask_master_password("Enter master password: ")
    try:
        services = vault.list_services(master)
    except VaultError as exc:
        print("Error: {}".format(exc), file=sys.stderr)
        return 1
    if not services:
        print("Vault is empty.")
        return 0
    print("Stored services:")
    for svc in services:
        print("  - {}".format(svc))
    return 0


def cmd_delete(args):
    vault = Vault(args.vault)
    master = _ask_master_password("Enter master password: ")
    try:
        removed = vault.delete_entry(master, args.service)
    except VaultError as exc:
        print("Error: {}".format(exc), file=sys.stderr)
        return 1
    if removed:
        print("Deleted entry for '{}'.".format(args.service))
    else:
        print("No entry found for '{}'.".format(args.service))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="password-manager",
        description="Generate strong passwords and store them in an encrypted file.",
    )
    parser.add_argument(
        "--vault",
        default="vault.enc",
        help="Path to the encrypted vault file (default: vault.enc)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_gen = sub.add_parser("generate", help="Generate a strong password.")
    p_gen.add_argument(
        "--mode",
        choices=["random", "words"],
        default="random",
        help="Generation mode: random characters or word-like chunks (default: random).",
    )
    p_gen.add_argument("--length", type=int, default=16, help="Password length (random mode).")
    p_gen.add_argument("--no-lower", action="store_true", help="Exclude lowercase letters.")
    p_gen.add_argument("--no-upper", action="store_true", help="Exclude uppercase letters.")
    p_gen.add_argument("--no-digits", action="store_true", help="Exclude digits.")
    p_gen.add_argument("--no-symbols", action="store_true", help="Exclude symbols.")
    p_gen.add_argument("--exclude-ambiguous", action="store_true", help="Exclude look-alike chars (i l 1 L o 0 O).")
    # word-mode options
    p_gen.add_argument("--words", type=int, default=3, help="Number of word chunks (words mode).")
    p_gen.add_argument("--separator", default="-", help="Separator between chunks (words mode).")
    p_gen.add_argument("--min-syllables", type=int, default=2, help="Min syllables per word (words mode).")
    p_gen.add_argument("--max-syllables", type=int, default=3, help="Max syllables per word (words mode).")
    p_gen.add_argument("--capitalize", action="store_true", help="Capitalize each chunk (words mode).")
    p_gen.set_defaults(func=cmd_generate)

    p_save = sub.add_parser("save", help="Save a service password to the vault.")
    p_save.add_argument("--service", required=True, help="Service name (e.g. github).")
    p_save.add_argument("--user", default="", help="Username/email for the service.")
    p_save.add_argument("--password", default="", help="Password to store (prompted if omitted).")
    p_save.add_argument(
        "--mode",
        choices=["random", "words"],
        default="random",
        help="Generation mode: random characters or word-like chunks (default: random).",
    )
    p_save.add_argument("--length", type=int, default=16, help="Length if generating a password (random mode).")
    p_save.add_argument("--no-lower", action="store_true")
    p_save.add_argument("--no-upper", action="store_true")
    p_save.add_argument("--no-digits", action="store_true")
    p_save.add_argument("--no-symbols", action="store_true")
    # word-mode options
    p_save.add_argument("--words", type=int, default=3, help="Number of word chunks (words mode).")
    p_save.add_argument("--separator", default="-", help="Separator between chunks (words mode).")
    p_save.add_argument("--min-syllables", type=int, default=2, help="Min syllables per word (words mode).")
    p_save.add_argument("--max-syllables", type=int, default=3, help="Max syllables per word (words mode).")
    p_save.add_argument("--capitalize", action="store_true", help="Capitalize each chunk (words mode).")
    p_save.set_defaults(func=cmd_save)

    p_get = sub.add_parser("get", help="Retrieve a stored password.")
    p_get.add_argument("--service", required=True, help="Service name to look up.")
    p_get.set_defaults(func=cmd_get)

    p_list = sub.add_parser("list", help="List all stored services.")
    p_list.set_defaults(func=cmd_list)

    p_del = sub.add_parser("delete", help="Delete a stored entry.")
    p_del.add_argument("--service", required=True, help="Service name to delete.")
    p_del.set_defaults(func=cmd_delete)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
