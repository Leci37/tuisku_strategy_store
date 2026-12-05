from anadir import patch
patch("e11", "11.5", mark="✅",
      got="Antes: 1 pedido de la cuenta, 1 favorita, 1 gratis y 1 prueba de correo. Después: el pedido sigue (user_id de la cuenta), "
          "con email, payer y buyer_hash vacíos (''); favoritas, gratis y pruebas, 0. El pedido sin cuenta de buyer@example.com, el correo "
          "que la cuenta demostró, también sigue y también sin correo, payer ni hash. La cuenta del núcleo queda como "
          "«closed-1-…@closed.zlecitool.invalid». `zt privacy status`: «Nada pendiente».",
      block="('FAKE-9DBFF0346D19', user_id=None, email='', payer='', buyer_hash='', 'PAID')\n('FAKE-F2A68032FF0F', user_id=1,    email='', payer='', buyer_hash='', 'PAID')")
