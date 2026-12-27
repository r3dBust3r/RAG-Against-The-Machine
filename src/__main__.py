from src.command_manager import CommandManager
from fire import Fire


def main() -> None:
    Fire(CommandManager())


if __name__ == '__main__':
    main()
