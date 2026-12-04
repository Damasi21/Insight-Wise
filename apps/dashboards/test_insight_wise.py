from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.contrib.staticfiles import finders
from apps.empresas.models import Empresa


class InsightWiseTests(TestCase):
    def test_identidade_padrao_e_logo_disponivel(self):
        self.assertEqual(settings.APP_BRAND_NAME, "Insight Wise")
        self.assertFalse(settings.ENABLE_PAYMENT_APPROVAL_DASHBOARD)
        self.assertIsNotNone(finders.find(settings.APP_BRAND_LOGIN_LOGO))
        response = self.client.get(reverse("accounts:login"))
        self.assertContains(response, "Entrar | Insight Wise")
        self.assertContains(response, "/static/brand/insight-wise.jpeg")
        self.assertContains(response, 'class="login-mobile-brand"')

    def test_aprovador_bloqueado_para_administrador(self):
        user = get_user_model().objects.create_superuser("admin_insight", "admin@example.com", "senha-teste")
        empresa = Empresa.objects.create(nome="Insight", nome_fantasia="Insight", cnpj="11.111.111/0001-11")
        self.client.force_login(user)
        response = self.client.get(reverse("dashboards:area", args=[empresa.slug, "financeiro"]))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "aprovacao-de-pagamentos")
        for slug in ("contas-a-pagar", "contas-a-receber"):
            self.assertContains(response, slug)
        for name, args, method in (
            ("dashboard", [empresa.slug, "financeiro", "aprovacao-de-pagamentos"], "get"),
            ("salvar_aprovacao_pagamentos", [empresa.slug], "post"),
            ("exportar_historico_aprovacao_pagamentos", [empresa.slug], "get"),
            ("nota_pagamento", [empresa.slug, 1], "get"),
        ):
            with self.subTest(endpoint=name):
                response = getattr(self.client, method)(reverse("dashboards:" + name, args=args))
                self.assertEqual(response.status_code, 404)
