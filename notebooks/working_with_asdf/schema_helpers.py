"""Helper functions for exploring the schemas of Roman data models.

This module is used by the ``working_with_asdf`` notebook. The code is kept out of the
notebook because it relies on a private ``roman_datamodels`` function (``_get_properties``)
whose location or behavior may change between releases.
"""

import asdf

# Private function: it may move or change in future roman_datamodels releases
from roman_datamodels._stnode._schema import _get_properties


def get_field_schema(model, field_path):
    """Return the full subschema for one field of a Roman datamodel.

    Parameters
    ----------
    model : roman_datamodels.datamodels.DataModel
        An open Roman datamodel.
    field_path : str
        Dot-separated path to the field relative to the ``roman`` node, for example
        ``'meta.instrument.detector'``.

    Returns
    -------
    dict
        The resolved subschema, including its type, title, description, allowed values
        and archive catalog mapping, where defined.

    Raises
    ------
    KeyError
        If a part of ``field_path`` cannot be found in the schema.
    """
    current = asdf.schema.load_schema(model.schema_uri, resolve_references=True)

    for key in field_path.split('.'):
        # Walk through allOf / properties
        for name, subschema in _get_properties(current):
            if name == key:
                current = subschema
                break
        else:
            # Fall back to direct access
            if key in current.get('properties', {}):
                current = current['properties'][key]
            else:
                raise KeyError(f"Could not find '{key}' in path '{field_path}'")

    return current
