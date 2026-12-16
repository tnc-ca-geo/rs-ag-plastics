# editing the geemap.ee_to_df function slightly due to an issue with it's drop call specifying axis
import ee

def ee_to_df_edit(
    ee_object,
    columns=None,
    remove_geom=True,
    sort_columns=False,
    **kwargs,
):
    """Converts an ee.FeatureCollection to pandas dataframe.

    Args:
        ee_object (ee.FeatureCollection): ee.FeatureCollection.
        columns (list): List of column names. Defaults to None.
        remove_geom (bool): Whether to remove the geometry column. Defaults to True.
        sort_columns (bool): Whether to sort the column names. Defaults to False.
        kwargs: Additional arguments passed to ee.data.computeFeature.

    Raises:
        TypeError: ee_object must be an ee.FeatureCollection

    Returns:
        pd.DataFrame: pandas DataFrame
    """
    if isinstance(ee_object, ee.Feature):
        ee_object = ee.FeatureCollection([ee_object])

    if not isinstance(ee_object, ee.FeatureCollection):
        raise TypeError("ee_object must be an ee.FeatureCollection")

    if remove_geom:
        data = ee_object.map(
            lambda f: ee.Feature(None, f.toDictionary(f.propertyNames().sort()))
        )
    else:
        data = ee_object

    kwargs["expression"] = data
    kwargs["fileFormat"] = "PANDAS_DATAFRAME"

    df = ee.data.computeFeatures(kwargs)

    if isinstance(columns, list):
        df = df[columns]

    if remove_geom and ("geo" in df.columns):
        df = df.drop(columns=["geo"])

    if sort_columns:
        df = df.reindex(sorted(df.columns), axis=1)

    return df