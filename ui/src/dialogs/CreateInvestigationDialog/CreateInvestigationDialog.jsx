import React, { Component, PureComponent } from 'react';
import {
  Button,
  Checkbox,
  Classes,
  InputGroup,
  Intent,
} from '@blueprintjs/core';
import { defineMessages, FormattedMessage, injectIntl } from 'react-intl';
import { compose } from 'redux';
import { connect } from 'react-redux';
import c from 'classnames';

import withRouter from 'app/withRouter';
import { createCollection, updateCollectionPermissions } from 'actions';
import { selectFeatureFlags } from 'selectors';
import { showWarningToast } from 'app/toast';
import { Language, Role } from 'components/common';
import FormDialog from 'dialogs/common/FormDialog';
import getCollectionLink from 'util/getCollectionLink';

import './CreateInvestigationDialog.scss';

const messages = defineMessages({
  label_placeholder: {
    id: 'case.label_placeholder',
    defaultMessage: 'Untitled investigation',
  },
  language_placeholder: {
    id: 'case.language_placeholder',
    defaultMessage: 'Select languages',
  },
  summary_placeholder: {
    id: 'case.summary',
    defaultMessage: 'A brief description of the investigation',
  },
  save: {
    id: 'case.save',
    defaultMessage: 'Save',
  },
  share_with: {
    id: 'case.users',
    defaultMessage: 'Search users',
  },
  title: {
    id: 'case.title',
    defaultMessage: 'Create an investigation',
  },
  email_placeholder: {
    id: 'case.share.email_placeholder',
    defaultMessage: 'E-mail address',
  },
  add_email: {
    id: 'case.share.add_email',
    defaultMessage: 'Add person by e-mail',
  },
  remove_email: {
    id: 'case.share.remove_email',
    defaultMessage: 'Remove',
  },
  invalid_email: {
    id: 'case.share.invalid_email',
    defaultMessage: 'Please enter a full, valid e-mail address.',
  },
});

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const isValidEmail = (email) => EMAIL_RE.test(email.trim());

let nextEmailRowId = 0;
const newEmailRow = () => ({
  key: `email-${nextEmailRowId++}`,
  email: '',
  read: true,
  write: false,
});

class PermissionRow extends PureComponent {
  render() {
    const { permission, onToggle, onRemove } = this.props;
    return (
      <tr>
        <td>
          <Role.Label role={permission.role} long icon={false} />
        </td>
        <td className="other-rows">
          <Checkbox
            checked={permission.read}
            onClick={() => onToggle(permission, 'read')}
          />
        </td>
        <td className="other-rows">
          <Checkbox
            checked={permission.write}
            onClick={() => onToggle(permission, 'write')}
          />
        </td>
        <td className="action-cell">
          <Button
            minimal
            small
            icon="trash"
            intent={Intent.DANGER}
            onClick={() => onRemove(permission)}
          />
        </td>
      </tr>
    );
  }
}

class EmailRow extends PureComponent {
  render() {
    const { row, onChange, onRemove, autoFocus, intl } = this.props;
    const trimmed = row.email.trim();
    const invalid = trimmed.length > 0 && !isValidEmail(trimmed);
    return (
      <tr className="email-row">
        <td>
          <InputGroup
            type="email"
            value={row.email}
            autoFocus={autoFocus}
            autoComplete="off"
            intent={invalid ? Intent.DANGER : Intent.NONE}
            placeholder={intl.formatMessage(messages.email_placeholder)}
            title={invalid ? intl.formatMessage(messages.invalid_email) : ''}
            onChange={(e) => onChange(row.key, 'email', e.target.value)}
            // keep Enter from submitting the surrounding form
            onKeyDown={(e) => e.key === 'Enter' && e.preventDefault()}
          />
        </td>
        <td className="other-rows">
          <Checkbox
            checked={row.read}
            onChange={() => onChange(row.key, 'read', !row.read)}
          />
        </td>
        <td className="other-rows">
          <Checkbox
            checked={row.write}
            onChange={() => onChange(row.key, 'write', !row.write)}
          />
        </td>
        <td className="action-cell">
          <Button
            minimal
            small
            icon="trash"
            intent={Intent.DANGER}
            aria-label={intl.formatMessage(messages.remove_email)}
            title={intl.formatMessage(messages.remove_email)}
            onClick={() => onRemove(row.key)}
          />
        </td>
      </tr>
    );
  }
}

class CreateInvestigationDialog extends Component {
  constructor(props) {
    super(props);
    this.state = {
      collection: {
        label: '',
        summary: '',
        casefile: true,
        languages: [],
      },
      permissions: [],
      emailRows: [],
      blocking: false,
    };

    this.onSubmit = this.onSubmit.bind(this);
    this.onChangeLabel = this.onChangeLabel.bind(this);
    this.onChangeSummary = this.onChangeSummary.bind(this);
    this.onAddRole = this.onAddRole.bind(this);
    this.onDeleteRole = this.onDeleteRole.bind(this);
    this.onToggle = this.onToggle.bind(this);
    this.onAddEmailRow = this.onAddEmailRow.bind(this);
    this.onChangeEmailRow = this.onChangeEmailRow.bind(this);
    this.onRemoveEmailRow = this.onRemoveEmailRow.bind(this);
    this.onSelectLanguages = this.onSelectLanguages.bind(this);
  }

  onAddRole(role) {
    this.setState(({ permissions }) => ({
      permissions: [...permissions, { role, read: true, write: false }],
    }));
  }

  onToggle(permission, flag) {
    this.setState(({ permissions }) => ({
      permissions: permissions.map((perm) => ({
        ...perm,
        [flag]: perm.role.id === permission.role.id ? !perm[flag] : perm[flag],
      })),
    }));
  }

  onDeleteRole(permission) {
    this.setState(({ permissions }) => ({
      permissions: permissions.filter(
        (perm) => perm.role.id !== permission.role.id
      ),
    }));
  }

  onAddEmailRow() {
    this.setState(({ emailRows }) => ({
      emailRows: [...emailRows, newEmailRow()],
    }));
  }

  onChangeEmailRow(key, field, value) {
    this.setState(({ emailRows }) => ({
      emailRows: emailRows.map((row) =>
        row.key === key ? { ...row, [field]: value } : row
      ),
    }));
  }

  onRemoveEmailRow(key) {
    this.setState(({ emailRows }) => ({
      emailRows: emailRows.filter((row) => row.key !== key),
    }));
  }

  onSelectLanguages(languages) {
    this.setState(({ collection }) => ({
      collection: { ...collection, languages },
    }));
  }

  onChangeLabel({ target }) {
    this.setState(({ collection }) => ({
      collection: { ...collection, label: target.value },
    }));
  }

  onChangeSummary({ target }) {
    this.setState(({ collection }) => ({
      collection: { ...collection, summary: target.value },
    }));
  }

  getEmailPermissions() {
    const { emailRows } = this.state;
    const seen = new Set();
    return emailRows
      .map(({ email, read, write }) => ({ email: email.trim(), read, write }))
      .filter(({ email }) => {
        const norm = email.toLowerCase();
        if (!email.length || seen.has(norm)) return false;
        seen.add(norm);
        return true;
      });
  }

  hasInvalidEmails() {
    const { emailRows } = this.state;
    return emailRows.some(({ email }) => {
      const trimmed = email.trim();
      return trimmed.length > 0 && !isValidEmail(trimmed);
    });
  }

  checkValid() {
    const { collection } = this.state;
    return collection.label.trim().length >= 3 && !this.hasInvalidEmails();
  }

  async onSubmit() {
    const {
      navigate,
      createCollection,
      toggleDialog,
      updateCollectionPermissions,
      preventRedirect,
    } = this.props;
    const { collection, permissions, blocking } = this.state;
    if (blocking || !this.checkValid()) return;
    this.setState({ blocking: true });
    try {
      const response = await createCollection(collection);
      const collectionId = response.data.id;
      const allPermissions = [...permissions, ...this.getEmailPermissions()];
      if (allPermissions.length) {
        await updateCollectionPermissions(collectionId, allPermissions);
      }
      this.setState({ blocking: false, emailRows: [] });
      if (preventRedirect) {
        toggleDialog(response.data);
      } else {
        navigate(getCollectionLink({ collection: response.data }));
      }
    } catch (e) {
      this.setState({ blocking: false });
      showWarningToast(e.message);
    }
  }

  renderShareWith() {
    const { intl, shareSuggestRoles } = this.props;
    const { permissions, emailRows, blocking } = this.state;
    const exclude = permissions.map((perm) => parseInt(perm.role.id, 10));
    const hasRows = permissions.length !== 0 || emailRows.length !== 0;
    return (
      <div className={Classes.FORM_GROUP}>
        <label className={Classes.LABEL}>
          <FormattedMessage id="case.share.with" defaultMessage="Share with" />
        </label>
        {hasRows && (
          <table className="settings-table">
            <thead>
              <tr>
                <th />
                <th>
                  <FormattedMessage
                    id="collection.edit.permissionstable.view"
                    defaultMessage="View"
                  />
                </th>
                <th>
                  <FormattedMessage
                    id="collection.edit.permissionstable.edit"
                    defaultMessage="Edit"
                  />
                </th>
                <th className="action-cell" />
              </tr>
            </thead>
            <tbody>
              {permissions.map((permission) => (
                <PermissionRow
                  key={permission.role.id}
                  permission={permission}
                  onToggle={this.onToggle}
                  onRemove={this.onDeleteRole}
                />
              ))}
              {emailRows.map((row, index) => (
                <EmailRow
                  key={row.key}
                  row={row}
                  intl={intl}
                  autoFocus={index === emailRows.length - 1}
                  onChange={this.onChangeEmailRow}
                  onRemove={this.onRemoveEmailRow}
                />
              ))}
            </tbody>
          </table>
        )}
        {shareSuggestRoles ? (
          <Role.Select onSelect={this.onAddRole} exclude={exclude} />
        ) : (
          <>
            <Button
              icon="plus"
              onClick={this.onAddEmailRow}
              disabled={blocking}
              text={intl.formatMessage(messages.add_email)}
            />
            <div className={Classes.FORM_HELPER_TEXT}>
              <FormattedMessage
                id="case.share.email_helper"
                defaultMessage="Enter the full e-mail address of each person you want to share this investigation with."
              />
            </div>
          </>
        )}
      </div>
    );
  }

  render() {
    const { intl, isOpen, toggleDialog } = this.props;
    const { collection, blocking } = this.state;
    const disabled = blocking || !this.checkValid();

    return (
      <FormDialog
        processing={blocking}
        icon="briefcase"
        className="CreateInvestigationDialog"
        isOpen={isOpen}
        title={intl.formatMessage(messages.title)}
        onClose={toggleDialog}
        enforceFocus={false}
        autoFocus={false}
      >
        <div
          className={c(Classes.DIALOG_BODY, 'CreateInvestigationDialog__body')}
        >
          <div className={Classes.FORM_GROUP}>
            <label className={Classes.LABEL} htmlFor="label">
              <FormattedMessage id="case.choose.name" defaultMessage="Title" />
              <div className={c(Classes.INPUT_GROUP, Classes.FILL)}>
                <input
                  id="label"
                  type="text"
                  className={Classes.INPUT}
                  autoComplete="off"
                  placeholder={intl.formatMessage(messages.label_placeholder)}
                  onChange={this.onChangeLabel}
                  value={collection.label}
                />
              </div>
            </label>
          </div>
          <div className={Classes.FORM_GROUP}>
            <label className={Classes.LABEL} htmlFor="summary">
              <FormattedMessage
                id="case.choose.summary"
                defaultMessage="Summary"
              />
              <div className={c(Classes.INPUT_GROUP, Classes.FILL)}>
                <textarea
                  id="summary"
                  className={Classes.INPUT}
                  placeholder={intl.formatMessage(messages.summary_placeholder)}
                  onChange={this.onChangeSummary}
                  value={collection.summary}
                />
              </div>
            </label>
          </div>
          <div className={Classes.FORM_GROUP}>
            <label className={Classes.LABEL}>
              <FormattedMessage
                id="case.chose.languages"
                defaultMessage="Languages"
              />
            </label>
            <Language.MultiSelect
              onSubmit={this.onSelectLanguages}
              values={collection.languages || []}
              inputProps={{
                inputRef: null,
                placeholder: intl.formatMessage(messages.language_placeholder),
              }}
            />
            <div className={Classes.FORM_HELPER_TEXT}>
              <FormattedMessage
                id="case.languages.helper"
                defaultMessage="Used for optical text recognition in non-Latin alphabets."
              />
            </div>
          </div>
          {this.renderShareWith()}
        </div>
        <div className={Classes.DIALOG_FOOTER}>
          <div className={Classes.DIALOG_FOOTER_ACTIONS}>
            <Button
              onClick={this.onSubmit}
              intent={Intent.PRIMARY}
              disabled={disabled}
              text={intl.formatMessage(messages.save)}
            />
          </div>
        </div>
      </FormDialog>
    );
  }
}

const mapStateToProps = (state) => ({
  shareSuggestRoles: !!selectFeatureFlags(state)?.share_suggest_roles,
});

export default compose(
  connect(mapStateToProps, { createCollection, updateCollectionPermissions }),
  withRouter,
  injectIntl
)(CreateInvestigationDialog);
