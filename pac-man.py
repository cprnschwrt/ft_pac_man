import sys
from parser import Parser
from engine import Pacman
from visu.styles import Palette, load_fonts
from visu.window import Window
from visu.title_bar import TitleBar
from visu.dialogs import CloseDialog


def main() -> None:

    if len(sys.argv) != 2:
        print("to execute the program run:\n",
              "python3 pac-man.py [the_config_file.json]")
        quit()


    game_config = Parser().parse_config_file(file_path=sys.argv[1])
    
    window = Window("ft_pac_man")
    window.title_bar = TitleBar(window)
    window.close_dialog = CloseDialog(window)
    window.fonts = load_fonts()
    window.palette = Palette()

    pacman = Pacman(game_config, window)
    pacman.launch()

if __name__ == "__main__":
    main()
