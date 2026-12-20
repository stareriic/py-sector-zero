from game.cli import parse_arguments
from game.game import Game


def main() -> None:
    """Тачка входа"""
    args = parse_arguments()

    game = Game(
        player_name=args.player,
        difficulty=args.difficulty,
    )

    game.run()


if __name__ == "__main__":
    main()