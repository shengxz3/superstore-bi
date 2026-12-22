import matplotlib

matplotlib.use("Agg")

import build_database
import build_processed_data
import dashboard


if __name__ == "__main__":
    build_processed_data.main()
    build_database.main()
    data = dashboard.load()
    for region in ["All", *sorted(data.region.unique())]:
        dashboard.export(data, region)
