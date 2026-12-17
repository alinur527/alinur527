# How this profile works

The profile belongs to [Alinur](https://github.com/alinur527). Open **Text profile & commit sources** in the [README](../README.md) for the project descriptions and six public commits behind the timeline. The dates are UTC author dates. The subjects are short English summaries from different repositories.

## Reading the charts

[GitHub’s GraphQL API](https://docs.github.com/en/graphql/reference/users) supplies the [snapshot](../art/activity.json). A refresh requests 365 dates, including the UTC date shown on the chart. That last day can still be in progress.

| Field | Definition |
| --- | --- |
| Commits, PRs, issues | Contributions GitHub attributes to this account in the window. PRs and issues count items opened. |
| Stars | Stars received across public repositories owned by the account at refresh time. |
| Repositories | All public repositories owned by the account, including forks and empty repositories. |
| Languages | Bytes reported by GitHub across owned public repositories, excluding forks. Imported or bundled code can affect the mix. |
| Calendar | The daily series from GitHub’s contribution calendar, oldest first. The total also includes activity such as repository creation and reviews. |
| Streaks | The current run ends on the snapshot date. The longest run is the maximum within the same 365 dates. A date with zero contributions ends a run. |

Daily attribution follows the API response. GitHub’s website may group contributions differently. The calendar starts on Sunday. The five shades represent 0, 1–2, 3–4, 5–7 and 8 or more contributions. The bars use a linear scale.

The language grid has 100 tiles. When there are more than six languages, the five largest have their own labels. The remaining languages are grouped under **Other**. Whole tiles and tenths of a percent are apportioned separately by largest remainder. The original byte counts remain in the snapshot.

## Updating

The [workflow](../.github/workflows/profile.yml) runs daily at 19:53 UTC (00:53 in Astana) and can also be started from [Actions](https://github.com/alinur527/alinur527/actions/workflows/profile.yml). It uses GitHub's repository-scoped token. No personal access token, third-party analytics endpoint or private repository URL is needed. GitHub can delay scheduled runs.

The preview job is read-only. Only a successful run on `main` can publish the README, snapshot and activity charts. An incomplete API result fails the build before any files are published. A run with unchanged data creates no commit.

To reproduce the checked-in profile offline with Python 3.11 or newer, run these commands from the repository root.

```sh
python3 tools/build.py
python3 tools/build.py --check
python3 -m unittest discover -s tools -p 'test_*.py' -v
```

Edit [content.py](../tools/content.py) for the copy and links. The generator writes the README and SVGs. Local builds use the saved snapshot. Keep live refreshes in Actions so that an owner token cannot introduce non-public activity.

## Artwork and resources

- The portrait is a new pixel illustration based on Alinur's supplied photo. Only a [64 × 64 palette grid](../art/portrait.grid) is stored here. The original photograph and the reference video are not included.
- The LED lettering, pictograms, charts, project emblems, contact symbols and terminal effects are original SVG drawings. The visual reference informed the layout. No frames, code, brand artwork, icon libraries or font files were copied. Product names identify the tools used. Trademarks belong to their owners.
- All text uses system monospace fonts. The artwork contains no scripts, external images, remote stylesheets or tracking pixels.
- [GitHub Markdown](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github) selects the desktop themes. Narrow layouts and [static images](../assets/still) use the browser’s colour preference inside the SVG. Some clients follow the device theme. Motion is optional and the fallback image for each panel is static.
- The renderer uses Python’s standard library. The only external workflow action is [actions/checkout](https://github.com/actions/checkout/tree/3d3c42e5aac5ba805825da76410c181273ba90b1), pinned by commit and distributed under the [MIT license](https://github.com/actions/checkout/blob/3d3c42e5aac5ba805825da76410c181273ba90b1/LICENSE).
