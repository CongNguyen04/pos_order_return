import { patch } from '@web/core/utils/patch'
import { SystemOrdersScreen } from '@pos_order_return_v18/screen/system_order_screen/system_order_screen'
import { usePos } from "@point_of_sale/app/store/pos_hook" 
import { useService } from "@web/core/utils/hooks" 
import { onMounted, useState } from "@odoo/owl" 

patch(SystemOrdersScreen.prototype, {
    setup() {
        this.pos = usePos() 
        this.ui = useState(useService("ui")) 
        this.dialog = useService("dialog") 

        this.state = useState({
            page: 1,
            search: { searchTerm: "", fieldName: "RECEIPT_NUMBER" },
            selectedOrder: null,
            orders: [],
            totalCount: 0,
            loading: false,
        }) 

        if (!this.get_status_hide_list) {
            onMounted(() => {
                setTimeout(() => this._fetchSystemOrders()) 
            }) 
        }
    },

    get get_status_hide_list() {
        return this?.pos?.company?.hide_list_order_pos
    },

    async _fetchSystemOrders() {
        if (this.get_status_hide_list) {
            const { searchTerm } = this.state.search 
            if (!searchTerm) {
                this.state.orders = [] 
                this.state.totalCount = 0 
                return 
            }
        }
       return super._fetchSystemOrders()
    }


})