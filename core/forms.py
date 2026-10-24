from django import forms


class BootstrapFormMixin:
    """Agrega las clases de Bootstrap 5 a todos los campos de un formulario."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            if isinstance(campo.widget, forms.CheckboxInput):
                clase = "form-check-input"
            elif isinstance(campo.widget, forms.Select):
                clase = "form-select"
            else:
                clase = "form-control"
            actual = campo.widget.attrs.get("class", "")
            campo.widget.attrs["class"] = f"{actual} {clase}".strip()
