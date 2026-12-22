"""What every model shares: names, unknown fields, unions, secrets."""

from collections.abc import Callable, Mapping
from typing import Annotated, Any, ClassVar, cast

from pydantic import BaseModel, ConfigDict, PlainSerializer, SecretStr, SerializationInfo, WithJsonSchema
from pydantic import Secret as PydanticSecret

REVEAL_SECRETS = "siteline.reveal_secrets"
"""The serialization context key that sends a `Secret` as it is.

The endpoints that send a body set it, so a passphrase reaches the console;
any other dump, such as an AI tool's result or a log, shows `**********`.
"""


def _dump_secret(value: SecretStr, info: SerializationInfo) -> str:
    context: object = info.context
    if isinstance(context, dict) and context.get(REVEAL_SECRETS):  # pyright: ignore[reportUnknownMemberType]
        return value.get_secret_value()
    return str(value)


type Secret = Annotated[SecretStr, PlainSerializer(_dump_secret, return_type=str, when_used="json")]
"""A password or passphrase: hidden in `repr`, logs and AI tools' results.

Read it with `.get_secret_value()`. Pass a plain `str` to set one.
"""

MASK = "**********"


def _mask(_: object) -> str:
    return MASK


# Dumped as the mask whatever `T` is, even an empty one (pydantic's own dumps
# "" for 0, "" or {}), and its output schema says so: MCP clients check a
# tool's result against it.
_MASKED_SCHEMA = WithJsonSchema({"type": "string", "format": "password", "writeOnly": True}, mode="serialization")

type Redacted[T] = Annotated[
    PydanticSecret[T], PlainSerializer(_mask, return_type=str, when_used="json"), _MASKED_SCHEMA
]
"""Personal or sensitive data siteline only reads, such as an owner's email.

Hidden in `repr`, logs and AI tools' results, always: unlike a `Secret`,
`REVEAL_SECRETS` doesn't reveal it, so no request body carries it. Read it
with `.get_secret_value()`, typed as `T`, as in `Redacted[float]`.
"""


class ApiModel(BaseModel):
    """The base of every UniFi model.

    Fields have Python names, and the API's camelCase names as aliases: pass
    either, and a dump with `by_alias` gives the API's.

    A field the model doesn't declare, such as one a newer UniFi Network
    adds, is dropped (pydantic's default), not kept: models reach AI tools'
    results, and only declared fields, with secrets masked, should. So an
    `update` built from a fetched model would reset the settings it doesn't
    hold: use `edit`, which works on the console's own JSON.
    `NETWORK_VERSIONS` says which UniFi Network the models are from.
    siteline's tests compare every live sample with its model's dump, so a
    field the console adds is noticed there, and declared.
    """

    model_config = ConfigDict(
        validate_by_name=True,
        validate_by_alias=True,
        serialize_by_alias=True,
        protected_namespaces=(),
    )

    # The fields that tell a union's variants apart, such as `type`. A model
    # built in code has them at their defaults, which `exclude_unset` would
    # leave out of a request: count them as set.
    _tags: ClassVar[tuple[str, ...]] = ()

    def model_post_init(self, context: Any, /) -> None:  # noqa: D102
        if self._tags:
            self.model_fields_set.update(self._tags)


def tag_of(field: str, attribute: str, labels: Mapping[str, str], other: str) -> Callable[[Any], str]:
    """Return a discriminator that labels a value by its tag, or as `other`.

    The tag is the `field` key of a dict from the API, or the `attribute` of
    a model. `labels` maps each tag the API sends, such as `IPV4`, to its
    variant's label. A union stays open this way: a variant a newer UniFi
    Network adds is decoded into the union's `Other...` model, with the
    fields every variant has, rather than failing.
    """

    def discriminate(value: object) -> str:
        tag: object = (
            cast("dict[str, object]", value).get(field) if isinstance(value, dict) else getattr(value, attribute, None)
        )
        return labels.get(tag, other) if isinstance(tag, str) else other

    return discriminate
