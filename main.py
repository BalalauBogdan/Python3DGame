from direct.showbase.ShowBase import ShowBase
from direct.gui.OnscreenText import OnscreenText
from direct.gui.DirectGui import DirectButton
from panda3d.core import TextNode, WindowProperties


class GameMenu(ShowBase):
    def __init__(self):
        ShowBase.__init__(self)

        windowProps = WindowProperties()
        windowProps.setTitle("Python 3D Game")
        self.win.requestProperties(windowProps)

        self.setBackgroundColor(0.1, 0.1, 0.2, 1)

        self.title = OnscreenText(
            text="Python 3D Game",
            pos=(0, 0.5),
            scale=0.15,
            fg=(1, 1, 1, 1),
            align=TextNode.ACenter
        )

        self.startButton = DirectButton(
            text="Start Game",
            scale=0.1,
            pos=(0, 0, 0.1),
            command=self.startGame,
            frameSize=(-4, 4, -1, 1),
            text_fg=(1, 1, 1, 1),
            frameColor=(0.2, 0.5, 0.2, 1),
            rolloverSound=None,
            clickSound=None
        )

        self.quitButton = DirectButton(
            text="Quit Game",
            scale=0.1,
            pos=(0, 0, -0.15),
            command=self.quitGame,
            frameSize=(-4, 4, -1, 1),
            text_fg=(1, 1, 1, 1),
            frameColor=(0.5, 0.2, 0.2, 1),
            rolloverSound=None,
            clickSound=None
        )

    def startGame(self):
        """Called when Start Game button is clicked"""
        print("Starting game...")
        # TODO: Add game start logic here

    def quitGame(self):
        """Called when Quit Game button is clicked"""
        print("Quitting game...")
        self.userExit()


if __name__ == "__main__":
    game = GameMenu()
    game.run()
