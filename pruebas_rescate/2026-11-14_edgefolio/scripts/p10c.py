from anadir import patch
patch("e10", "10.12b", mark="✅",
      got="«Si m•••@pruebas.test puede entrar aquí, le hemos mandado un enlace…»; el correo «Tu enlace para entrar en tuisku» trae el enlace y el código de 8 cifras; abierto en otro navegador y pulsado «Entrar», lleva a /cuenta («Mi cuenta»), con la sesión abierta",
      note="Va a «Mi cuenta» y no a /mine porque la cuenta tenía contraseña y entra por primera vez con el enlace: la contraseña deja de valer y el núcleo lleva a «Mi cuenta», como dice la guía (§8, «Entrar»). Entrar así demuestra el correo para el núcleo, no para la tienda.")
