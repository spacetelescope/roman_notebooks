"""
Ensure that references to roman_notebooks version numbers in notebooks
(kernelspec metadata and Markdown kernel selection instructions) and
CITATION.cff are in line with a given tag. If not, edit them in place.
Also edits release-date key in citation file.
"""

import datetime
import itertools
import nbformat
import re
from argparse import ArgumentParser
from packaging.version import Version
from pathlib import Path
from zoneinfo import ZoneInfo


def update_version_citation_file(new_version):
    """
    Scan CITATION.cff and replace the version and release-date keys if the
    former is different than before. If so, save the result.

    Reads file as string instead of with yaml.safe_load() to avoid losing
    design choices (skipped lines, quotation marks, comments) in original file.

    Parameters
    ----------

    new_version : packaging.version.Version
        The new version of the roman_notebooks repository.
    """
    citation_file_path = Path('CITATION.cff')
    time_zone = ZoneInfo('America/New_York')
    date_str = datetime.datetime.now(time_zone).strftime('%Y-%m-%d')

    # get text of citation file
    cite_text = citation_file_path.read_text(encoding='utf-8')

    version_pattern = r'(?<![\w-])version:[ \t]+\d+(\.\d+)+'
    current_version = re.search(version_pattern, cite_text)

    if current_version is None:
        raise ValueError('version key missing from CITATION.cff')

    # substitute version and released keys while avoiding accidental edits of
    # other keys that may end with their names (e.g., cff-version and version)
    if Version(current_version.group().split()[-1]) != new_version:
        cite_text = re.sub(version_pattern,
                           rf"version: {new_version}", cite_text)
        cite_text = re.sub(r'(?<![\w-])date-released:[ \t]+\d{4}-\d{1,2}-\d{1,2}',
                           rf"date-released: {date_str}", cite_text)

        # save edited citation file if changes were made
        print(f"{citation_file_path} updated")
        citation_file_path.write_text(cite_text, encoding='utf-8')


def update_version_notebooks(new_version, edit_dates):
    """
    Scan every notebook that uses a RomanNexus-kernel and, if the major.minor
    version number has changed, update the kernelspec metadata and Markdown user
    instructions with the new number. If the notebook was edited since the
    previous release, update its "Updated On" Markdown entry.

    If either operation caused a change, save the modified notebook.

    Parameters
    ----------

    new_version : packaging.version.Version
        The new version of the roman_notebooks repository.
    edit_dates : dict
        Keys are the paths of notebooks edited since the last release;
        values are the dates (YYYY-MM-DD) those edits took place.
    """
    # get paths of all notebooks
    notebook_paths = Path('notebooks').glob('*/*.ipynb')
    notebook_paths = itertools.chain(
        [Path('contributing/notebook_template/notebook_template.ipynb')],
        notebook_paths
    )

    for nb_path in notebook_paths:
        nb_file = nbformat.read(nb_path, as_version=4)
        display_prefix = 'RomanNexus-'  # formerly "Roman Research Nexus "
        kernel_version = f"{new_version.major}.{new_version.minor}"

        # edit kernelspec metadata with major.minor version instead of full
        new_kernel_display_name = f"{display_prefix}{kernel_version}"
        new_kernel_name = f"{display_prefix.lower()}{kernel_version}"

        # check whether change occurred from previous. assign new if so
        changed = (
            nb_file.metadata.kernelspec.display_name != new_kernel_display_name
            or nb_file.metadata.kernelspec.name != new_kernel_name
        )
        if changed:
            nb_file.metadata.kernelspec.display_name = new_kernel_display_name
            nb_file.metadata.kernelspec.name = new_kernel_name

        for cell in nb_file.cells:
            if cell.cell_type == "markdown":
                # update markdown instructions for selecting the proper kernel
                og_source = cell.source
                cell.source = re.sub(
                    r'(Roman Research Nexus[ \t]+|RomanNexus-)\d+(\.\d+)+',
                    rf"{new_kernel_display_name}", cell.source
                )
                cell.source = re.sub(
                    r'(Roman Research Nexus[ \t]+|RomanNexus-)\{VERSION\}',
                    rf"{display_prefix}{{VERSION}}", cell.source
                )
                # if notebook changed since last release, edit "Updated On" date
                if nb_path in edit_dates.keys():
                    cell.source = re.sub(
                        r'\*{0,2}Updated On:\*{0,2}.+',
                        rf"**Updated On:** {edit_dates[nb_path]}", cell.source
                    )
                # record whether cell changed
                changed |= (og_source != cell.source)

        # save edited notebook if changes were made
        if changed:
            print(f"{nb_path} updated")
            nbformat.write(nb_file, nb_path, version=4)


def main():
    parser = ArgumentParser()
    parser.add_argument('--new_tag',
                        help=('The proposed tag to compare to release versions '
                              'mentioned in citation file and notebook kernels'),
                        type=str)
    parser.add_argument('--nb_edit_dates',
                        help=('Last edited dates for notebooks modified since '
                              'last release. Per line: `path/to/nb YYYY-MM-DD`'),
                        type=str)
    args = parser.parse_args()

    # turn string argument into dict with relevant notebook paths as keys and
    # last-updated dates as values
    nb_edit_dates = {Path(split[0]): split[1] for split in
                     [line.split() for line in args.nb_edit_dates.split('\n')]}

    update_version_citation_file(Version(args.new_tag))
    update_version_notebooks(Version(args.new_tag), nb_edit_dates)


if __name__ == "__main__":
    main()
