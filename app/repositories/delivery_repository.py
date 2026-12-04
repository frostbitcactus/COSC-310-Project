import json, os
from pathlib import Path
from app.schemas.delivery import DeliveryStatus, DeliveryReading, DeliveryUpdating, DeliveryWriting

class DeliveryRepository:
    def __init__(self, path : Path):
        self.path = path

    def _read_deliveries(self) -> list[DeliveryReading]:
        if not self.path.exists():
            return []

        with self.path.open("r") as file:
            records = json.load(file)
        return [DeliveryReading(**record) for record in records]

    def _save_deliveries(self, deliveries : list[DeliveryReading]) -> None:
        temp_path : Path = self.path.with_suffix(self.path.suffix + ".tmp")
        try:
            with temp_path.open("w") as file:
                json.dump([delivery.model_dump(mode = "json") for delivery in deliveries], file, indent = 4)

            os.replace(temp_path, self.path)

        except Exception:
            if temp_path.exists():
                temp_path.unlink()
            raise

    def get_all(self) -> list[DeliveryReading]:
        return self._read_deliveries()

    def get_by_id(self, delivery_id : str) -> DeliveryReading | None:
        return next((delivery for delivery in self._read_deliveries() if delivery.id == delivery_id) , None)

    def get_by_order_id(self, order_id : str) -> DeliveryReading | None:
            return next((delivery for delivery in self._read_deliveries() if delivery.order_id == order_id) , None)

    def create_delivery(self, delivery_id : str, data : DeliveryWriting) -> DeliveryReading:
        deliveries : list[DeliveryReading] = self._read_deliveries()

        delivery : DeliveryReading = DeliveryReading(
            id = delivery_id,
            order_id = data.order_id,
            driver_id = None,
            status = DeliveryStatus.PENDING
        )

        deliveries.append(delivery)
        self._save_deliveries(deliveries)
        return delivery

    def update_delivery(self, delivery_id : str, data : DeliveryUpdating) -> DeliveryReading | None:
        deliveries : list[DeliveryReading] = self._read_deliveries()

        for index, delivery in enumerate(deliveries):
            if delivery.id != delivery_id:
                continue

            updated_delivery = DeliveryReading(**{**delivery.model_dump(), **data.model_dump(exclude_unset=True, exclude_none=True)})
            deliveries[index] = updated_delivery
            self._save_deliveries(deliveries)
            return updated_delivery
        return None