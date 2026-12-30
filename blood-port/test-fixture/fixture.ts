import {test as base,expect} from '@playwright/test';
import {fixtureRoutes} from '../font-routes.mjs';
export const test=base.extend({
 context: async ({context},use)=>{await fixtureRoutes(context); await use(context);}
});
export {expect};
