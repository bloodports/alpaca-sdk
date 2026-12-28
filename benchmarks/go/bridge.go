// Build overlay only. Call the SDK's private dispatcher with a synthetic handler.
package stream

func OfflineDispatcher(handle func(Trade)) func([]byte) error {
	c := &client{handler: &stocksMsgHandler{tradeHandler: handle}}
	return c.handleMessage
}
