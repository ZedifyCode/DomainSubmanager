#!/usr/bin/python
# coding: utf-8
import public
import json

class domainsubmanager_main:
    # Constructor/Initialization if needed
    def __init__(self):
        pass

    # Method to retrieve all existing sites/domains
    def get_all_sites(self, args):
        try:
            # Query the sites table to get website IDs and domain names
            # 'sites' table typically contains the main domains (pid=0 or type 0)
            sites = public.M('sites').field('id,name,path').order('id asc').select()
            return public.returnMsg(True, sites)
        except Exception as e:
            return public.returnMsg(False, 'Error fetching sites: ' + str(e))

    # Method to create a new subdomain
    def create_subdomain(self, args):
        # Extract necessary data from frontend request
        main_domain_id = args.main_domain_id
        subdomain_name = args.subdomain_name # e.g., 'sub.maindomain.com'
        domain_path = args.domain_path # The directory to bind the subdomain to (e.g., /www/wwwroot/maindomain.com/sub)

        # 1. Check if the subdomain already exists in the sites table
        check = public.M('sites').where('name=?',(subdomain_name,)).count()
        if check > 0:
            return public.returnMsg(False, 'Subdomain already exists!')

        # 2. Add the subdomain using the public API/function used by aaPanel for adding domains
        # The key function is typically public.mod.site.AddDomain or similar
        # Since the internal public module can change, using the available APIs is safer.
        # However, for internal plugins, you often call internal methods.
        
        # You'll need to simulate the parameters required by the internal function
        # A common approach in aaPanel plugins is to use bt.site.AddDomain or directly
        # calling a method that mimics adding a new domain, where the subdomain
        # is treated as an alias or a new site bound to a path.
        
        # A simplified example for adding the subdomain to an existing site's domain list:
        # NOTE: This part requires precise knowledge of the *current* aaPanel internal API
        # The actual subdomain creation is usually done via a function that modifies the 
        # site's domain list and reloads the web server config.
        
        # If you were to treat it as a new site (not recommended for true subdomains):
        # result = public.mod.site.AddSite(args) 

        # For a subdomain as part of the main site (most common for simple subdomains):
        import panelSite
        site_class = panelSite.site()
        add_domain_args = public.dict_obj()
        add_domain_args.id = main_domain_id
        add_domain_args.domain = subdomain_name
        
        # This is the actual function to add a domain/subdomain alias to an existing site.
        result = site_class.AddDomain(add_domain_args)
        
        if result['status']:
            # 3. You may also need to adjust the path if you want a separate directory
            # For a dedicated directory, you would typically treat it as a new website
            # which is complex. Sticking to the AddDomain is for *domain alias*.
            # If you want a different root path, you would need to use AddSite.

            # Log the action
            public.WriteLog('Plugin', 'Created subdomain: %s for site ID: %s' % (subdomain_name, main_domain_id))
            return public.returnMsg(True, 'Subdomain created successfully!')
        else:
            return public.returnMsg(False, 'Failed to create subdomain: ' + result['msg'])


    # Method to delete a subdomain
    def delete_subdomain(self, args):
        subdomain_name = args.subdomain_name
        main_domain_id = args.main_domain_id

        # 1. Get the site ID to which the subdomain is attached
        # In aaPanel, subdomains are typically managed as domains under the main site's ID (pid).
        
        # 2. Delete the domain (subdomain) using the internal function
        import panelSite
        site_class = panelSite.site()
        del_domain_args = public.dict_obj()
        del_domain_args.id = main_domain_id # The site ID it belongs to
        del_domain_args.domain = subdomain_name # The exact domain/subdomain name
        del_domain_args.webname = subdomain_name # required by some versions/functions

        # This is the function to delete a domain/subdomain alias from an existing site.
        result = site_class.DelDomain(del_domain_args)
        
        if result['status']:
            public.WriteLog('Plugin', 'Deleted subdomain: %s from site ID: %s' % (subdomain_name, main_domain_id))
            return public.returnMsg(True, 'Subdomain deleted successfully!')
        else:
            return public.returnMsg(False, 'Failed to delete subdomain: ' + result['msg'])

    # Method to retrieve all subdomains (by fetching all domains for a site)
    def get_subdomains_list(self, args):
        main_domain_id = args.main_domain_id
        
        try:
            # Get the list of domains (includes subdomains and aliases) for the site
            domains = public.M('domain').where('pid=?',(main_domain_id,)).field('id,name,port,addtime').select()
            return public.returnMsg(True, domains)
        except Exception as e:
            return public.returnMsg(False, 'Error fetching subdomains: ' + str(e))

# Helper to convert dict to object for internal API calls
class public.dict_obj(dict):
    __getattr__ = dict.get
    __setattr__ = dict.__setitem__
    __delattr__ = dict.__delitem__
