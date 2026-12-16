# Orders and Cancellation

## Order statuses
- **Processing:** the order was received and is being prepared. It has not left our warehouse.
- **Shipped:** the order has left our warehouse and is with the carrier.
- **Delivered:** the carrier confirmed delivery.
- **Cancelled:** the order was cancelled and will not ship.

## Cancelling an order
You can cancel an order only while its status is **Processing**. Once an order is
**Shipped**, it can no longer be cancelled. After delivery you can return it instead
(see the Refunds and Returns article).

To cancel, provide the order ID. Cancellation takes effect immediately and a refund
is issued to the original payment method.

## Changing an order
We cannot edit items or the shipping address after an order is placed. If an order is
still Processing, cancel it and place a new one.