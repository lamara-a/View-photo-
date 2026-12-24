import os
import sys
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.scatter import Scatter
from kivymd.uix.button import MDRectangleFlatIconButton
from kivy.utils import platform
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.image import Image
from kivy.uix.modalview import ModalView
from kivymd.app import MDApp
from kivymd.uix.filemanager import MDFileManager
from kivy.uix.image import AsyncImage
from kivymd.uix.fitimage import FitImage

KV = '''
MDScreen:
    md_bg_color: 0, 0, 0, 1

    MDBoxLayout:
        orientation: "vertical"
        padding: "8dp"
        spacing: "8dp"
        MDGridLayout:
            id: boite
            cols: 3
            spacing: "8dp"
            adaptive_height: True
            MDRectangleFlatIconButton:
                icon: "folder"
                text: "Ouvrir dossier"
                size_hint:(.45,None)
                pos_hint: {"center_x":.3,"center_y":.90}
                on_release: app.ouvrir_manager()
            MDRectangleFlatIconButton:
                icon: "close"
                text: "Fermer"
                size_hint:(.45,None)
                pos_hint: {"center_x": .75,"center_y":.90}
                on_release: app.fermer()

        MDScrollView:
            MDGridLayout:
                id: boite
                cols: 3
                spacing: "8dp"
                adaptive_height: True
'''

class ImagePleinEcran(ButtonBehavior, AsyncImage):
    pass
class ImageCliquable(ButtonBehavior, FitImage):
    pass


class TestApp(MDApp):
    def on_start(self):
        if platform == "android":
            self.demander_acces()

    def demander_acces(self):
        from jnius import autoclass
        version = autoclass("android.os.Build$VERSION")

        if version.SDK_INT < 30:  # Android 10 et moins
            from android.permissions import request_permissions, Permission
            request_permissions([
                Permission.READ_EXTERNAL_STORAGE,
                Permission.WRITE_EXTERNAL_STORAGE,
            ])
            return

        Environment = autoclass("android.os.Environment")
        if not Environment.isExternalStorageManager():
            Intent = autoclass("android.content.Intent")
            Settings = autoclass("android.provider.Settings")
            Uri = autoclass("android.net.Uri")
            activite = autoclass("org.kivy.android.PythonActivity").mActivity
            intent = Intent(
                Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,
                Uri.parse("package:" + activite.getPackageName()),
            )
            activite.startActivity(intent)

    def build(self):
        self.images = []
        self.file_manager = MDFileManager(
            exit_manager=self.fermer_manager,
            select_path=self.choisir_dossier,
        )
        return Builder.load_string(KV)

    def ouvrir_manager(self):
        self.file_manager.show("/storage/emulated/0/")

    def fermer_manager(self, *args):
        self.file_manager.close()

    def choisir_dossier(self, chemin):
        if os.path.isfile(chemin):  # on a touché un fichier
            chemin = os.path.dirname(chemin)
        self.fermer_manager()
        self.charger_images(chemin)

    def charger_images(self, dossier):
        boite = self.root.ids.boite
        boite.clear_widgets()
        extensions = (".jpg", ".jpeg", ".png", ".webp")

        self.images = [
            os.path.join(dossier, nom)
            for nom in sorted(os.listdir(dossier))
            if nom.lower().endswith(extensions)
        ]

        for i, chemin in enumerate(self.images):
            img = ImageCliquable(
                source=chemin,
                size_hint_y=None,
                height=dp(150),
                radius=[dp(20)] * 4,
            )
            img.bind(on_release=lambda inst, i=i: self.photo(i))
            boite.add_widget(img)

    def photo(self, i):
        vue = ModalView()

        zoom = Scatter(
            size_hint=(None, None),
            size=Window.size,
            do_rotation=False,
            scale_min=1,
            scale_max=8,
        )
        pho = AsyncImage(
            source=self.images[i],
            size=Window.size,
            fit_mode="contain",
        )
        zoom.add_widget(pho)

        def toucher(widget, touch):
            if touch.is_double_tap:
                vue.dismiss()
                return True
            return False

        zoom.bind(on_touch_down=toucher)
        vue.add_widget(zoom)
        vue.open()
    def fermer(self):
            sys.exit()
            


if __name__ == '__main__':
    TestApp().run()
