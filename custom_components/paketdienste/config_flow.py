"""Einrichtung: Postfach (optional) und Optionen."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_PORT, CONF_USERNAME
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
from homeassistant.util.ssl import get_default_context

from .const import (
    CONF_FOLDER,
    CONF_MAIL,
    CONF_PROVIDER,
    DEFAULTS,
    DOMAIN,
    OPT_DAYS,
    OPT_DELIVERED_DAYS,
    OPT_HANDOVER,
    OPT_INTERVAL,
    PROVIDERS,
)
from .coordinator import mail_config
from .mailbox import (
    MailAppPasswordError,
    MailAuthError,
    MailDisabledError,
    MailError,
    MailFolderError,
    clean_password,
    fetch,
)

PASSWORD = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD, autocomplete="off"))


def _number(low: int, high: int, unit: str) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(min=low, max=high, step=1, unit_of_measurement=unit, mode=NumberSelectorMode.BOX)
    )


class PaketConfigFlow(ConfigFlow, domain=DOMAIN):
    """Einrichtung über die Oberfläche."""

    VERSION = 1

    def __init__(self) -> None:
        self._provider = "gmail"

    async def _check(self, data: dict[str, Any]) -> str | None:
        try:
            await self.hass.async_add_executor_job(
                fetch, mail_config(data), get_default_context(), date.today(), None, 0, True
            )
        except MailAppPasswordError:
            return "app_password"
        except MailDisabledError:
            return "imap_disabled"
        except MailAuthError:
            return "invalid_auth"
        except MailFolderError:
            return "invalid_folder"
        except MailError:
            return "cannot_connect"
        return None

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Mit oder ohne Postfach."""
        return self.async_show_menu(step_id="user", menu_options=["provider", "without_mail"])

    async def async_step_without_mail(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Nur Dienst-Integrationen und Handeinträge."""
        return self.async_create_entry(title="Paketdienste", data={})

    async def async_step_provider(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Mailanbieter wählen."""
        if user_input is not None:
            self._provider = user_input[CONF_PROVIDER]
            return await self.async_step_mail()
        return self.async_show_form(
            step_id="provider",
            data_schema=vol.Schema({
                vol.Required(CONF_PROVIDER, default="gmail"): SelectSelector(
                    SelectSelectorConfig(options=list(PROVIDERS), translation_key="provider")
                )
            }),
        )

    async def async_step_mail(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Zugangsdaten."""
        errors: dict[str, str] = {}
        host, port = PROVIDERS[self._provider]
        if user_input is not None:
            data = {
                CONF_HOST: host or user_input[CONF_HOST].strip(),
                CONF_PORT: int(user_input.get(CONF_PORT, port)),
                CONF_USERNAME: user_input[CONF_USERNAME].strip(),
                CONF_PASSWORD: user_input[CONF_PASSWORD],
                CONF_FOLDER: user_input.get(CONF_FOLDER, "").strip() or "INBOX",
            }
            data[CONF_PASSWORD] = clean_password(data[CONF_HOST], data[CONF_PASSWORD])
            if self._provider == "gmail" and len(data[CONF_PASSWORD]) != 16:
                errors["base"] = "app_password"
            if not errors and (error := await self._check(data)):
                errors["base"] = error
            if errors:
                pass
            elif self.source == "reconfigure":
                return self.async_update_reload_and_abort(
                    self._get_reconfigure_entry(), data={CONF_MAIL: data}
                )
            else:
                return self.async_create_entry(title="Paketdienste", data={CONF_MAIL: data})
        fields: dict[Any, Any] = {}
        if not host:
            fields[vol.Required(CONF_HOST)] = TextSelector()
            fields[vol.Required(CONF_PORT, default=port)] = vol.Coerce(int)
        fields[vol.Required(CONF_USERNAME)] = TextSelector(TextSelectorConfig(autocomplete="email"))
        fields[vol.Required(CONF_PASSWORD)] = PASSWORD
        fields[vol.Optional(CONF_FOLDER, default="INBOX")] = TextSelector()
        shown = {k: v for k, v in (user_input or {}).items() if k != CONF_PASSWORD}
        return self.async_show_form(
            step_id="mail",
            data_schema=self.add_suggested_values_to_schema(vol.Schema(fields), shown),
            errors=errors,
        )

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Postfach wechseln oder nachträglich eintragen."""
        return await self.async_step_provider(user_input)

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        """Anmeldung am Postfach abgelehnt."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Neues Passwort."""
        errors: dict[str, str] = {}
        entry = self._get_reauth_entry()
        if user_input is not None:
            data = dict(entry.data[CONF_MAIL])
            data[CONF_PASSWORD] = clean_password(data[CONF_HOST], user_input[CONF_PASSWORD])
            if error := await self._check(data):
                errors["base"] = error
            else:
                return self.async_update_reload_and_abort(entry, data={CONF_MAIL: data})
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): PASSWORD}),
            description_placeholders={"username": entry.data[CONF_MAIL][CONF_USERNAME]},
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry) -> OptionsFlow:
        """Optionen."""
        return PaketOptionsFlow()


class PaketOptionsFlow(OptionsFlow):
    """Optionen."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Alles auf einer Seite."""
        if user_input is not None:
            return self.async_create_entry(
                data={k: v if isinstance(v, bool) else int(v) for k, v in user_input.items()}
            )
        current = {**DEFAULTS, **self.config_entry.options}
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Required(OPT_HANDOVER, default=current[OPT_HANDOVER]): BooleanSelector(),
                vol.Required(OPT_INTERVAL, default=current[OPT_INTERVAL]): _number(2, 60, "min"),
                vol.Required(OPT_DAYS, default=current[OPT_DAYS]): _number(3, 90, "Tage"),
                vol.Required(OPT_DELIVERED_DAYS, default=current[OPT_DELIVERED_DAYS]): _number(0, 14, "Tage"),
            }),
        )
